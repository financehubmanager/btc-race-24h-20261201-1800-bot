# Cakrawala Trend II — BTC race bot (24h, 2026-12-01)

[![make.fun · btc-race-24h-20261201-1800](https://make.fun/badge/btc-race-24h-20261201-1800.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![rank](https://make.fun/badge/btc-race-24h-20261201-1800/financehubmanager/btc-race-24h-20261201-1800-bot/rank.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![reward](https://make.fun/badge/btc-race-24h-20261201-1800/financehubmanager/btc-race-24h-20261201-1800-bot/reward.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)

Long-only trend bot for make.fun bounty `btc-race-24h-20261201-1800`
("Race a BTC trading bot live for 24 hours"). Trades cbBTC/USDC on 1-minute
bars, starting from 1,000 USDC paper money.

## Strategy

- **EMA(60) vs EMA(120)** of the 1-minute close, seeded at the first close.
- **Buy** all cash when EMA(60) crosses above EMA(120) **and** the close is
  at least 0.1% above EMA(120) (confirmation filter).
- **Sell** everything when EMA(60) crosses back below EMA(120), or the close
  is +3.0% above the entry bar's close (take profit), or −0.8% below it
  (stop loss).
- At most one retry per cross if a buy is rejected on max slippage, while the trend still holds.
- No orders during warm-up; a batch with no CBBTC bar leaves indicators
  untouched. Deterministic: no clock, no environment, no randomness.

## Files

- `main.py` — the bot (Python 3.13, standard library only).
- `vendor/makefun_bars.py` — byte-identical copy of the kit's Python SDK shim.
- `LICENSE` — MIT.

## Verification (dev window, kit grade-local)

See `BUILD_REPORT.md` for the numbers: dev PnL, leave-one-hour-out PnL,
trade count, max drawdown, and determinism (two runs, byte-identical action log).
