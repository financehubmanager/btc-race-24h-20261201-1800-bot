# SIM-JUDGE REPORT (OBJEKTIF) — Cakrawala Trend II (btc-race-24h-20261201-1800)

Gerbang untuk bot program-scored (bukan duel AI): angka grade-local resmi
yang diverifikasi independen 2×, bukan opini model.

## Verdict: WORTH SUBMIT

| Kriteria gerbang | Nilai (grade-local 2× independen) | Lolos |
|---|---|---|
| dev PnL > 0 | +$24,92 (24.920.637 micro-USDC) | ✓ |
| leave-one-hour-out > 0 | +$9,47 (24,92 − 15,45 blok jam ke-8) | ✓ |
| guardrail ≥ 1 trade | 6 trade | ✓ |
| guardrail max DD ≤ 25% | 1,44% | ✓ |
| determinisme (2 run) | action_log_sha256 identik cc0f1517… | ✓ |

## Bukti
- grade-local `--driver process --worktree` 2× (koordinator lanjutan,
  2 Des ~05:00 WIB): semua metrik identik dengan klaim builder DAN identik
  antar run — net PnL +$24,92, 6 trade, 0 rejected, win 66,7%, DD 1,44%,
  fee $2,46, sharpe 0,0343, exposure 52,9%.
- Blok per jam ($): [0,0,0,3,29,5,61,4,74,−1,61,−1,47,15,45,0,0,0,0,1,09,
  3,42,1,37,5,78,−1,08,−0,54,−3,23,0,−0,01,−7,89,0]; jumlah +$24,92.
- Out-of-sample (builder, jendela 30 Nov): EMA 60/120 +$24,33 / LOO +$9,55 —
  hampir identik dengan jendela baru; dua kandidat lain ditolak karena LOO
  negatif di jendela lama (Donchian 120/90 −$6,77; EMA 50/120 −$0,39).
- Uji edge sintetis 7/7 lolos sesudah perbaikan (retry tepat 1×, warm-up
  membangun EMA, flat/downtrend 0 order, crash/recovery buy+TP).

## Kejujuran / risiko (bukan alasan menahan submit)
- Trade count rendah (6 di dev): bila hari race datar tanpa cross lolos
  konfirmasi → 0 trade → gagal guardrail. Varian yang lebih aktif semuanya
  merugi di satu atau kedua jendela uji — tidak ada alternatif yang terbukti
  lebih baik.
- Konsentrasi PnL: blok jam ke-8 (+$15,45) = 62% total; LOO +$9,47 memberi
  margin, tapi satu swing yang terlewat (mis. buy ditolak slippage) bisa
  memangkas hasil mendekati nol.
- Paruh kedua dev baru merugi bila dihitung sendiri (−$6,56 split-half);
  bila race window mirip paruh kedua saja (choppy + turun), bot bisa finis
  negatif — stop loss −0,8% membatasi tiap kekalahan dan bot duduk di cash
  saat tidak ada tren naik.
- Pelajaran kampanye (BTC 4h Drift Rider): edge dev yang bertumpu pada satu
  jam terbaik tidak mentransfer. Di sini LOO +$9,47 > 0 DAN konsisten di
  kedua jendela (+$9,47 baru vs +$9,55 lama) — syarat kampanye terpenuhi.
