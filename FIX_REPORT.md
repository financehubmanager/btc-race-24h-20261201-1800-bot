# FIX REPORT — Cakrawala Trend II (btc-race-24h-20261201-1800)

Fixer: koordinator lanjutan (persetujuan user 2 Des 2026 04:42 WIB).
Dasar: TEST_REPORT staged run 04:07 (tester terblokir execution-risk check
sebelum grade-local; cacat #2/#3 SEDANG, #4 KECIL — semua dikonfirmasi dari
kode sebelum diperbaiki). Satu putaran perbaikan, lalu uji ulang penuh.

## Perbaikan

### #2 [SEDANG] Retry dibatasi tepat 1× per cross
- Masalah: fill buy `rejected` → `retry_buy = True`; tiap penolakan berikut
  mempersenjatai ulang flag, jadi retry berulang tiap bar selama tren
  bertahan — bukan "satu kali" seperti docstring.
- Perbaikan (`main.py`):
  - `self.retry_used` baru; di-reset saat cross-up baru (`crossed_up`) dan
    saat buy ter-fill.
  - Fill buy `rejected`: hanya bila `retry_used` masih False → `retry_buy =
    True`, `retry_used = True`; bila sudah dipakai → `retry_buy = False`.
  - Docstring diperbarui: "At most one retry per cross".
- Bukti: uji edge T4 (semua fill buy ditolak) → tepat 2 percobaan buy
  (awal + 1 retry), lalu berhenti meski tren bertahan.

### #3 [SEDANG] Warm-up bars membangun EMA; guard memakai fresh_bars
- Masalah: `on_batch` return sebelum update EMA saat `state.warming_up`,
  dan guard `state.seq < SLOW_SPAN` menghitung batch warm-up juga — bila
  hello membawa `warmup_bars` (mis. 120), EMA di bar scored pertama baru
  dari 1 bar dan cross bisa terpicu dari EMA 2 bar.
- Perbaikan (`main.py`):
  - Cabang `state.warming_up`: tidak pernah order, TAPI bar fresh tetap
    meng-update EMA + `fresh_bars` + `prev_diff`.
  - Guard menjadi `self.fresh_bars < SLOW_SPAN` (menghitung bar fresh,
    termasuk warm-up), bukan `state.seq`.
- Bukti: uji edge T5 — 120 bar warm-up naik → tidak ada order selama
  warm-up dan tidak ada cross palsu pada 10 bar scored pertama; warm-up
  flat + ramp scored → tepat 1 buy dari cross yang sah.

### #4 [KECIL] `peak_close` dihapus (dead code)
- `peak_close` dilacak tapi tidak pernah dibaca (tidak ada trailing stop).
  Semua referensi dihapus; tidak ada perubahan perilaku.

## Dampak pada angka dev (grade-local resmi 2×, --driver process)
- Sesudah perbaikan: net PnL **+$24,92**, 6 trade, 0 rejected, win 66,7%,
  max DD 1,44%, fee $2,46 — **identik** dengan klaim builder.
- `action_log_sha256` **cc0f1517e365874085a823dc4ab4d93fbdaa684213981d3c7234d08436487336**
  — identik dengan builder DAN identik antara 2 run independen (determinisme
  terbukti). Wajar: 0 fill ditolak di dev (jalur retry tidak tersentuh) dan
  grade-local memakai warm-up 0 (jalur warm-up tidak tersentuh).
- Blok per jam identik dengan builder; LOO = 24,92 − 15,45 = **+$9,47 > 0**.

## File diubah
- `main.py` saja (8 edit: docstring, `__init__`, fill handler, cabang
  warm-up, guard, reset retry saat cross, hapus `peak_close` di 2 tempat).
- `vendor/makefun_bars.py` tidak disentuh (sha256 tetap
  `80452b00d2eb1e9c959e73d41cda6ca726cdbe7bfa4065d48278c22eccd276ff`).
