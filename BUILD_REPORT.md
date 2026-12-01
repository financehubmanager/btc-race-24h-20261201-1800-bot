# BUILD REPORT — Cakrawala Trend II (btc-race-24h-20261201-1800)

Bot: EMA trend-follower, long-only, cbBTC/USDC, 1-minute bars, 1.000 USDC paper.
Repo lokal: `~/workspace/makefun/btc-race-24h-20261201-1800-bot/` (belum ada repo
GitHub, belum di-push, belum di-submit — sesuai brief; langkah run berikutnya).

## 1. Strategi

- **EMA(60) vs EMA(120)** dari close 1-menit, seed = close pertama, update
  `ema += 2/(span+1) * (close - ema)` (float64, deterministik).
- **Masuk** full size (seluruh cash) saat EMA(60) cross ke atas EMA(120) **dan**
  close ≥ 0,1% di atas EMA(120) (filter konfirmasi). Jendela masuk = bar cross
  + 1 bar berikutnya: pada ramp bersih, konfirmasi bisa tertinggal 1 bar dari
  cross, dan entry exact-bar saja akan melewatkan seluruh swing.
- **Keluar** seluruh posisi saat cross balik ke bawah, atau close ≥ +3,0% dari
  close entry (take profit), atau ≤ −0,8% (stop loss).
- Satu kali retry bila order buy ditolak (max slippage) sementara tren +
  konfirmasi masih berlaku.
- Bar yang hilang tidak mengubah indikator (batch tanpa bar CBBTC tidak
  meng-update EMA); batch warm-up tidak pernah trading. Tanpa jam, env, atau
  randomness.

## 2. Analisa dev window baru (1.440 bar, 1 Des 18:00 UTC – 2 Des 18:00 UTC)

- Harga 57.832–61.401 USDC; tutup +2,87% vs buka; buy-and-hold net **+$25,39**
  (1 trade, DD 2,02%).
- 145/1.440 bar flat; depth open 543 rb–1,12 jt USDC; round trip full-size
  ≈ 26 bps. Edge ada di swing multi-jam, bukan noise menitan.

## 3. Pemilihan parameter (bukan sekali tembak)

Grid ~130 konfigurasi (EMA cross, Donchian, buy-and-hold) pada simulator
offline yang mereplikasi matematika fill kit persis (fee 4 bps + slippage
2 bps + impact `1 + a/D` per open depth, integer truncation), lalu
**diuji out-of-sample pada dev window bounty 24 jam sebelumnya (30 Nov,
flat +0,15%)** — jendela yang berbeda total.

| Kandidat | Dev baru PnL / LOO | Dev lama PnL / LOO | Putusan |
|---|---|---|---|
| Donchian 120/90 | +$33,85 / +$20,53 | +$4,64 / **−$6,77** | tolak — LOO negatif di jendela lama |
| Donchian 120/60 | +$25,62 / +$18,03 | **−$24,03** / −$32,76 | tolak — merugi di jendela lama |
| EMA 50/120 TP2,0/SL0,8 | +$24,91 / +$16,01 | +$11,03 / **−$0,39** | tolak — LOO negatif di jendela lama |
| **EMA 60/120 TP3,0/SL0,8 conf 0,1%** | **+$24,92 / +$9,47** | **+$24,33 / +$9,55** | **pilih — hampir identik di kedua jendela** |
| EMA 65/120 TP3,0/SL0,8 conf 0,1% | +$31,99 / +$18,76 | +$24,33 / +$9,54 | cadangan (hanya 4 trade di dev baru) |

Plateau lebar: fast 55–70 / slow 120–140, TP 2,5–3,0%, conf 0,1% semuanya
PnL +$16–32 dan LOO +$4–19 di kedua jendela — edge berasal dari swing-nya,
bukan konstanta yang disetel tajam. Dipilih EMA 60/120 (tengah plateau,
trade terbanyak: 6 di dev baru, 4 di dev lama).

Perbaikan dari uji edge: entry exact-bar saja GAGAL pada ramp sintetis
(konfirmasi tertinggal 1 bar dari cross → 0 order). Jendela grace 1 bar
memperbaiki itu (buy masuk di bar 151 pada uji ramp) dengan biaya NOL di
kedua jendela nyata; grace 2+ bar justru menambah trade yang merugi, dan
"armed sampai entry" (tanpa batas) menurunkan LOO jendela lama ke +$4,78 —
jadi grace dipatok tepat 1 bar.

## 4. Hasil grade-local resmi (kit, `--driver process`, 2 run)

```
net_pnl_quote_units : 24.920.637 micro-USDC = +$24,92  (return +2,492%)
trades              : 6 (3 round trip, win rate 66,7%, 0 rejected)
max_drawdown        : 1,444%   (guardrail ≤ 25% — lolos, margin besar)
fees                : $2,46
sharpe              : 0,0343   sortino: 0,0559   exposure: 52,9%
guardrails          : 6 trade ≥ 1 ✓, drawdown 1,44% ≤ 25% ✓
dev gate            : PnL +$24,92 > 0 ✓ (boleh race)
action_log_sha256   : cc0f1517e365874085a823dc4ab4d93fbdaa684213981d3c7234d08436487336
result_sha256       : 7871f41032f25be26b496db4769e9d15c6771ed3adf392c14306271bdafae7a0
l1 reproduced       : true
```

Hasil grade-local **persis sama** dengan backtest offline (PnL, trade, fee,
blok per jam identik) — model fill offline sudah benar.

## 5. Uji leave-one-hour-out (LOO) — gate kampanye

PnL per blok 1 jam (resmi, dari grade-local), dalam $:

```
[0, 0, 0, 3,29, 5,61, 4,74, -1,61, -1,47, 15,45, 0, 0, 0, 0,
 1,09, 3,42, 1,37, 5,78, -1,08, -0,54, -3,23, 0, -0,01, -7,89, 0]
```

- Total +$24,92; blok terbaik (jam ke-8) +$15,45.
- **LOO = 24,92 − 15,45 = +$9,47 > 0 ✓** — edge tidak bertumpu pada satu jam.
- LOO jendela lama (out-of-sample): +$9,55 — konsisten.
- Blok negatif terbesar −$7,89 (jam ke-22, satu trade kalah + biaya).

## 6. Determinisme

- `grade-local` menjalankan bot 2x: `l1 reproduced: true`, dan
  `action_log_sha256` identik (`cc0f1517…`) di dua pemanggilan grade-local
  yang terpisah.
- Bot tidak membaca jam/env/random; satu-satunya input adalah bar + fills.

## 7. Uji edge (stream protokol sintetis langsung ke main.py, Python 3.13)

- 200 bar flat: 0 order, exit 0, tanpa stderr. Benar — tidak ada cross.
- Bar hilang (setiap bar ke-7 kosong) + ramp naik +0,1%/bar: buy di bar 151
  (grace 1 bar bekerja), sell TP di bar 182, exit 0, 1 reply per batch.
- Crash −1% lalu recovery +0,2%/bar: buy di bar 172, sell TP di bar 187.
- Downtrend −0,1%/bar: 0 order — tidak pernah masuk pasar turun.
- Semua uji: 1 reply per batch, `seq` di-echo, tidak ada protocol violation.

## 8. Check resmi (`node cli/makefun.mjs check --worktree`)

- **Pass**: competition_open, snapshot (5 file, 51.176 byte), license_osi (MIT),
  entrypoint (main.py → python3.13).
- **FAIL (expected)**: `transcripts_present` — belum ada bundle transkrip
  (dibuat/dilampirkan di langkah submit oleh parent).
- 5 item "at submission" (repo_public, repo_owner, repo_created_after_open,
  commit_in_repo, duplicate_snapshot) — urusan langkah submit, bukan builder.

## 9. Risiko utama

1. **Trade count rendah (6 trade di dev).** Bila hari race datar tanpa cross
   yang lolos filter konfirmasi, bot bisa 0 trade → gagal guardrail (di bawah
   semua entry yang memenuhi bar). Mitigasi parsial: grace 1 bar + retry;
   varian yang lebih aktif semuanya merugi di satu atau kedua jendela uji.
2. **Regime change.** Kedua jendela uji menguntungkan, tapi paruh kedua dev
   baru merugi bila dihitung sendiri (1 trade, −$6,56 pada split-half);
   seluruh profit datang dari swing jam ke-3–8 dan ke-13–16. Bila race window
   mirip paruh kedua saja (choppy + turun), bot bisa finis negatif — tapi
   stop loss −0,8% membatasi tiap kekalahan dan bot duduk di cash saat
   tidak ada tren naik.
3. **Satu swing yang terlewat = sebagian besar PnL hilang.** Blok jam ke-8
   (+$15,45) adalah 62% dari total PnL; LOO +$9,47 memberi margin, tapi bila
   swing sebesar itu terlewat di race (mis. order buy ditolak slippage),
   hasil bisa mendekati nol.
4. **Drawdown kecil (1,44%)** — guardrail drawdown praktis aman; stop loss
   −0,8% per trade berarti 3 trade kalah beruntun ≈ −2,4% + biaya.
5. **PnL pada fee ganda** tidak dilaporkan grade-local di sini (field kosong
   pada driver process), tapi fee hanya $2,46 dari PnL $24,92 — fee ganda
   masih menyisakan ≈ +$22,46.

## 10. Langkah verifikasi yang dijalankan

1. Backtest offline atas 1.440 bar dev baru + 1.440 bar dev lama (grid ~130
   konfigurasi, 3 keluarga strategi) — EMA 60/120 terpilih.
2. `grade-local --driver process --worktree` 2x — skor identik dengan
   backtest, action log byte-identik antar run.
3. Uji edge sintetis: flat, missing bars + ramp, crash/recovery, downtrend —
   lolos (termasuk perbaikan grace 1 bar yang ditemukan dari uji ini).
4. `makefun check --worktree` — semua gate lolos kecuali transcripts_present.
5. `git commit` lokal (lihat bawah). TIDAK ada push / repo GitHub / submit.

## 11. File

- `main.py` — bot (ditulis sendiri dari nol; Python 3.13, stdlib saja).
- `vendor/makefun_bars.py` — salinan byte-identik `kit/sdk/makefun_bars.py`
  (sha256 `80452b00d2eb1e9c959e73d41cda6ca726cdbe7bfa4065d48278c22eccd276ff`).
- `LICENSE` — MIT. `README.md` — ringkasan. `BUILD_REPORT.md` — file ini.

## 12. Catatan lingkungan

- Kit ini tidak punya `python3.13` di PATH dan Docker tidak tersedia, jadi
  Python 3.13.18 (python-build-standalone) dipasang di
  `~/workspace/tools/python3.13/` agar `grade-local --driver process` bisa
  jalan. Bot di-grading server memakai image python3.13 yang di-pin kit,
  jadi instalasi lokal ini tidak memengaruhi entry.
