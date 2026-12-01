# TEST REPORT — Cakrawala Trend II (btc-race-24h-20261201-1800)

Tester independen (koordinator lanjutan; persetujuan user 2 Des 2026 04:42 WIB).
Repo lokal: `~/workspace/makefun/btc-race-24h-20261201-1800-bot/`
Kit: `~/workspace/makefun/btc-race-24h-20261201-1800-kit/btc-race-24h-20261201-1800-kit/`
Tanggal: 2 Des 2026 ~04:50–05:00 WIB. Deadline bounty: 3 Des 2026 01:00 WIB.

## VERDICT: LAYAK SUBMIT — 0 cacat KRITIS / SEDANG tersisa

Menggantikan TEST_REPORT staged run 04:07 (tester itu terblokir execution-risk
check sebelum grade-local; verdictnya PERLU PERBAIKAN semata-mata karena
verifikasi independen belum jalan). Semua yang tertunda itu kini dijalankan:
grade-local resmi 2× + uji edge sintetis 7/7, sesudah satu putaran perbaikan
(FIX_REPORT.md: retry 1×, warm-up membangun EMA, hapus dead code).

## 1. Verifikasi independen — grade-local resmi 2× (--driver process)

Perintah (dari dir kit, `python3.13` dari `~/workspace/tools/python3.13/` di PATH):
`node cli/makefun.mjs grade-local --kit . --bot <repo> --driver process --worktree --json`

| Ukuran | Klaim builder | Terukur run 1 | Terukur run 2 | Cocok |
|---|---|---|---|---|
| net PnL | +$24,92 | +$24,92 (24.920.637 micro-USDC) | +$24,92 | ya |
| trades | 6 | 6 | 6 | ya |
| rejected | 0 | 0 | 0 | ya |
| win rate | 66,7% | 66,7% | 66,7% | ya |
| max drawdown | 1,44% | 1,444% | 1,444% | ya |
| fees | $2,46 | $2,46 (2.457.533 micro-USDC) | $2,46 | ya |
| sharpe / sortino | 0,0343 / 0,0559 | 0,0343 / 0,0559 | sama | ya |
| exposure | 52,9% | 52,9% | 52,9% | ya |
| action_log_sha256 | cc0f1517… | cc0f1517e365874085a823dc4ab4d93fbdaa684213981d3c7234d08436487336 | sama persis | ya |

- Status kedua run: `finished`, `valid: true`, `error: null`.
- **Determinisme terbukti**: action_log byte-identik antara 2 run independen
  DAN identik dengan yang diklaim builder.
- Blok per jam ($): `[0, 0, 0, 3,29, 5,61, 4,74, -1,61, -1,47, 15,45, 0, 0, 0, 0,
  1,09, 3,42, 1,37, 5,78, -1,08, -0,54, -3,23, 0, -0,01, -7,89, 0]` — jumlah
  +$24,92; blok terbaik jam ke-8 +$15,45.
- **LOO = 24,92 − 15,45 = +$9,47 > 0** ✓ (gate kampanye; dihitung dari
  output grade-local resmi, bukan dari laporan builder).
- Guardrail: 6 trade ≥ 1 ✓; drawdown 1,44% ≤ 25% ✓.
- Perbaikan fixer TIDAK mengubah angka dev (0 fill ditolak + warm-up 0 di
  grade-local, jadi kedua jalur yang diperbaiki tidak tersentuh di dev) —
  dibuktikan oleh action_log yang identik dengan builder.

## 2. Uji edge sintetis (post-fix, /tmp/edge_test_1800.py, Python 3.13)

Bot didorong langsung lewat `BarsState` shim (tanpa wire): 7/7 LOLOS.
- T1 flat 200 bar → 0 order ✓
- T2 flat 150 bar lalu ramp +0,1%/bar → buy + TP sell ✓
- T3 bar hilang (tiap bar ke-7 kosong) + ramp → buy di jendela grace ✓
- T4 SEMUA fill buy ditolak → tepat 2 percobaan buy (awal + 1 retry), lalu
  berhenti meski tren bertahan ✓ (bukti perbaikan #2)
- T5 warm-up 120 bar naik → 0 order selama warm-up, 0 cross palsu pada 10
  bar scored pertama; warm-up flat + ramp scored → tepat 1 buy ✓ (bukti #3)
- T6 crash −1% lalu recovery +0,2%/bar → buy + TP sell ✓
- T7 downtrend −0,1%/bar → 0 order ✓
- Catatan: ramp yang dimulai dari bar 0 tidak menghasilkan buy (cross
  terpakai selama guard 120 bar) — perilaku yang sama di kode builder
  sebelum perbaikan, bukan regresi; uji T2/T3/T4 memakai 150 bar flat dulu
  agar cross terjadi sesudah guard, seperti uji builder.

## 3. Telaah statis (diwarisi dari tester run 04:07, dikonfirmasi ulang)
- `vendor/makefun_bars.py` sha256 `80452b00…276ff` = salinan kit persis ✓.
- `main.py` tanpa network/env/random/jam (import hanya `os`, `sys`) ✓.
- Order ≤ 1 per reply; long-only, full-size buy dari `state.cash`; sell
  seluruh qty; `max_slippage_bps` 100 ✓.
- Dataset dev kit 1.440 bar, 0 gaps ✓.
- Kuota (status --competition, 2 Des ~04:45 WIB): `can_submit=true`,
  entries_made 0, day cap 6/6, hard limit 40/40, entry fee null.
- `owner.json` belum ada di repo — urusan langkah bundle/submit, bukan cacat.

## 4. Cacat — semua tertutup
- #1 [KRITIS, run 04:07] grade-local terblokir execution-risk check →
  TERATASI oleh persetujuan user 04:42 WIB; grade-local 2× kini jalan (§1).
- #2 [SEDANG] retry berulang → DIPERBAIKI (FIX_REPORT.md), dibuktikan T4.
- #3 [SEDANG] warm-up tidak membangun EMA → DIPERBAIKI, dibuktikan T5.
- #4 [KECIL] `peak_close` dead code → DIHAPUS.
- #5 [KECIL] `owner.json` belum ada → langkah bundle/submit.
- #6 [INFO] trade count rendah (6) + konsentrasi PnL (jam ke-8 = 62%) →
  risiko yang dicatat builder; tidak ada varian yang terbukti lebih baik di
  kedua jendela uji. Bukan cacat; dicatat untuk sim-judge.

## 5. Kesimpulan
LAYAK SUBMIT: angka builder terkonfirmasi independen 2× (PnL, trade,
determinisme byte-identik), LOO +$9,47 > 0, guardrail lolos, uji edge 7/7,
0 cacat KRITIS/SEDANG tersisa.
