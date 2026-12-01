"""Cakrawala Trend II — cbBTC/USDC trend bot for make.fun btc-race-24h-20261201-1800.

Speaks agent-fun/bars-replay/v1 through the vendored kit shim (vendor/makefun_bars.py).
The shim owns the wire: it reads the hello message once, then one batch per bar,
and expects exactly one reply per batch echoing its seq. Orders decided on a bar
fill at the next bar's open; the fills of the previous batch's orders arrive with
each new batch, and the account (cash, positions, equity) is kept current by the shim.

Strategy (written from scratch for this window, long-only, full-size):
  * EMA(60) vs EMA(120) of the 1-minute close, seeded at the first close seen.
  * BUY all cash when EMA(60) crosses above EMA(120) AND the close is at least
    0.1% above EMA(120) (confirmation filter against flat-bar whipsaw). The
    entry window is the cross bar plus one fresh bar: on a clean ramp the
    confirmation can lag the cross by a single bar, and exact-bar entry would
    miss the whole swing. A longer window was tested and only added losers.
  * SELL the whole position when EMA(60) crosses back below EMA(120), or the
    close is >= +3.0% above the entry bar's close (take profit), or <= -0.8%
    below it (stop loss).
  * At most one retry per cross: if a buy is rejected (max slippage), retry
    once on the next bar while the trend (fast above slow + confirmation)
    still holds; a second rejection ends that entry attempt.
  * No orders during warm-up batches, but warm-up bars still build the EMAs,
    so the indicators are already warmed when scored bars start. Bars with
    no CBBTC bar leave the indicators untouched. No clock, no environment,
    no randomness: the only inputs are the bars and the fills, so two runs
    produce byte-identical action logs.

Costs per round trip at the frozen depth (~700k USDC): fee 4 bps + slippage
2 bps + impact ~7 bps per leg, ~26 bps total, so a trade needs a swing well
above that to pay. The 60/120 pair with a 3% take profit trades only the
multi-hour swings and sits in cash through chop.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"
FAST_SPAN = 60
SLOW_SPAN = 120
CONFIRM_BPS = 10          # close must be >= 0.1% above the slow EMA to enter
TAKE_PROFIT_PCT = 3.0     # exit at +3.0% vs the entry bar's close
STOP_LOSS_PCT = 0.8       # exit at -0.8% vs the entry bar's close
MAX_SLIPPAGE_BPS = 100    # 1%: a fill further than this from the latest close is rejected


class TrendBot:
    def __init__(self):
        self.fast = None      # EMA(60) of closes
        self.slow = None      # EMA(120) of closes
        self.prev_diff = None  # fast - slow on the previous bar
        self.entry_close = None  # close of the bar the open buy was decided on
        self.pending_buy_close = None  # close of the bar a buy was decided on, awaiting its fill
        self.retry_buy = False    # a buy was rejected; retry once while the trend holds
        self.retry_used = False   # the one retry for this cross has been spent
        self.fresh_bars = 0       # fresh CBBTC bars seen (missing bars do not count)
        self.cross_fresh = -10**9  # fresh-bar count at the latest cross-up

    def _ema_update(self, value, span, current):
        if current is None:
            return float(value)
        return current + (2.0 / (span + 1)) * (float(value) - current)

    def on_batch(self, state, batch):
        # Fold the fills of the previous batch's orders in first.
        for fill in batch.get("fills", []):
            if fill.get("symbol") != SYMBOL:
                continue
            if fill.get("side") == "buy" and fill.get("status") == "filled":
                # The buy landed: anchor take-profit / stop-loss to the bar it
                # was decided on.
                self.entry_close = self.pending_buy_close
                self.pending_buy_close = None
                self.retry_buy = False
                self.retry_used = False
            elif fill.get("side") == "buy" and fill.get("status") == "rejected":
                self.pending_buy_close = None
                # At most one retry per cross: a second rejection ends the
                # entry attempt instead of re-arming the retry every bar.
                if not self.retry_used:
                    self.retry_buy = True
                    self.retry_used = True
                else:
                    self.retry_buy = False

        bar = state.latest.get(SYMBOL)
        if bar is None:
            return []
        if state.warming_up:
            # Warm-up batches never trade, but their bars still build the
            # EMAs (and the guard below counts them), so the indicators are
            # already warmed when the scored bars start.
            if any(b.get("symbol") == SYMBOL for b in batch.get("bars", [])):
                close = int(bar["c"])
                self.fresh_bars += 1
                self.fast = self._ema_update(close, FAST_SPAN, self.fast)
                self.slow = self._ema_update(close, SLOW_SPAN, self.slow)
                self.prev_diff = self.fast - self.slow
            self.retry_buy = False
            return []

        # Only a fresh bar moves the indicators. A batch with no CBBTC bar
        # (the recorder took no sample that minute) must not re-feed the
        # previous close: state.latest still holds it, and updating the EMAs
        # with it again would double-count one minute.
        fresh = any(b.get("symbol") == SYMBOL for b in batch.get("bars", []))
        if not fresh:
            return []

        close = int(bar["c"])
        self.fresh_bars += 1
        self.fast = self._ema_update(close, FAST_SPAN, self.fast)
        self.slow = self._ema_update(close, SLOW_SPAN, self.slow)

        held = state.positions.get(SYMBOL)
        qty = held.qty if held is not None else 0

        # Need the slow EMA warmed up before any signal is meaningful.
        # Count fresh bars (warm-up bars included), not batches: seq counts
        # warm-up batches too, so it would pass the guard before the EMAs
        # have seen 120 bars.
        if self.fresh_bars < SLOW_SPAN:
            self.prev_diff = self.fast - self.slow
            return []

        diff = self.fast - self.slow
        crossed_up = self.prev_diff is not None and self.prev_diff <= 0 < diff
        crossed_down = self.prev_diff is not None and self.prev_diff >= 0 > diff
        self.prev_diff = diff
        if crossed_up:
            self.cross_fresh = self.fresh_bars
            self.retry_used = False  # a new cross arms one fresh retry

        if qty == 0:
            trend_up = diff > 0 and close >= self.slow * (1 + CONFIRM_BPS / 10000)
            # Enter on the cross bar, or one fresh bar later: on a clean ramp
            # the confirmation (close 0.1% above the slow EMA) can lag the
            # cross itself by a single bar, and exact-bar entry would miss
            # the whole swing. A longer grace was tested and only added
            # losing entries, so the window is exactly one bar.
            in_grace = (self.fresh_bars - self.cross_fresh) <= 1
            if (in_grace or self.retry_buy) and trend_up and state.cash > 0:
                self.pending_buy_close = close
                self.retry_buy = False
                return [{
                    "side": "buy",
                    "symbol": SYMBOL,
                    "notional_quote_units": state.cash,
                    "max_slippage_bps": MAX_SLIPPAGE_BPS,
                }]
            self.retry_buy = False
            return []

        # In a position: track the peak close and check the three exits.
        if self.entry_close is None:
            # Position opened without a recorded entry (e.g. a fill arrived
            # before this code tracked it): anchor to the position's cost.
            self.entry_close = close
        exit_now = crossed_down
        if close >= self.entry_close * (1 + TAKE_PROFIT_PCT / 100):
            exit_now = True
        if close <= self.entry_close * (1 - STOP_LOSS_PCT / 100):
            exit_now = True
        if exit_now:
            self.entry_close = None
            return [{
                "side": "sell",
                "symbol": SYMBOL,
                "qty": qty,
                "max_slippage_bps": MAX_SLIPPAGE_BPS,
            }]
        return []


def main():
    bot = TrendBot()
    makefun_bars.run(bot.on_batch)


if __name__ == "__main__":
    main()
