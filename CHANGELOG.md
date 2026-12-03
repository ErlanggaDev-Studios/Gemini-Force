# Changelog

Riwayat perubahan aturan, satu entri per versi kontrak. Nomor versi mengikuti
frontmatter masing-masing file; riwayat commit sebelum 1.5 ada di `git log`.

## [1.5] — 2026-12-03

### Ditambahkan
- **Pasal A5 — Current Information First** di `base-rule.md`: fakta yang bergerak
  (rilis/versi, harga, kebijakan, pejabat, jadwal, statistik, fitur produk, reaksi
  publik) wajib dicek ke sumber terbaru sebelum diucapkan; data dari ingatan hanya
  petunjuk, bukan bukti. Nilai yang bisa berubah menyebut tanggal/versi berlakunya,
  dan klaim ditandai belum terverifikasi bila pencarian gagal.
- Klausa pengecualian korpus tersegel: A5 tidak pernah membuka segel modul `01`.
- Invarian kedelapan di quality gate (`A5 Current`) dan rujukan A5 di rung 1 tangga
  presedensi.
- `prompt test/base-rule.md` untuk menguji A1–A5 secara manual.
- `CHANGELOG.md`, `LICENSE` (MIT), dan workflow CI yang menjalankan
  `check-conformance.py` serta `evals/run.py --validate`.

### Diubah
- Kontrak anchor naik ke `requires: base-rule >= 1.5`; seluruh modul dan skill inti
  kini mengutip `A1`–`A5`.
- `07-web-research-grounding.md` tidak lagi mendaftar ulang pemicu fakta bergerak;
  daftar itu milik A5, dan `07` menjalankan retrieval-nya.
- Batas rantai kombo diseragamkan menjadi tiga langkah di README, router, dan
  diagnostics.
- Bagian instalasi README dirapikan menjadi satu tabel dan satu blok salin.
- `evals/run.py` menambah mode `--with-base` (anchor + modul) dan metrik kesegaran
  (`dated`) untuk prompt yang bergerak.
- `tools/check-conformance.py` menambah paritas versi anchor, konsistensi batas
  rantai, kewajiban menyebut `prompt test/`, `CHANGELOG.md`, dan `LICENSE`, serta
  pengecekan klausa pengecualian segel.

### Catatan
- Baseline eval belum terukur; angka baru ada setelah `--baseline` dijalankan dengan
  endpoint model yang berbayar.
