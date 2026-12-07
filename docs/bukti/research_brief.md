# IEEE Research Brief — Sistem Manajemen Kafe Belbel Cafe

## Sumbu Terdeteksi

`material_scope=code-and-logs + literature-pack (mixed); output_target=research-brief; cleanup_level=standard`

Sumber dibaca: `kafe.py`, `gui_kafe.py`, `docs/kode_sebelum/`, `docs/bukti/hasil_benchmark.json`, `docs/bukti/bench_kafe.py`, `docs/bukti/buat_grafik.py`, template IEEE dosen, serta jurnal [2]–[4].

## Material Inventory

- **Notes:** template paper review lama di `../project uas/panduan_panduan_template_paper_pbo_studi_kasus_proyek_lama.md` (status: solid sebagai studi pendahulu internal).
- **Code:** `kafe.py` 11 kelas; `gui_kafe.py` PyQt6; salinan sebelum di `docs/kode_sebelum/` (solid).
- **Experiments:** `docs/bukti/hasil_benchmark.json` — waktu 4 peran, sensitivitas 3 posisi, bootstrap CI, uji tanda, memori 7 pengukuran, metrik AST, kesetaraan perilaku (solid).
- **Literature:** GoF [1], Rochimah dkk. [2] (DOI dikoreksi jadi `...3098`), Hsu dkk. [3], Wedyan & Abufakher [4], docs Python [6][7] (solid/partial untuk [5] internal).
- **Figures/tables:** `gambar1`–`gambar6`, Tabel I–VII di `docs/bukti/buat_paper.py` (solid).
- **Unknown / skipped:** runtime GUI tidak dijalankan (headless); teks penuh [2] dan [3] tidak dibaca, hanya abstrak dan metadata (partial).

## IEEE Research Brief

- **Working title:** Penerapan Analogi Pola Desain pada Sistem Manajemen Kafe: Komparasi Kode Sebelum dan Sesudah Disertai Bukti Terukur.
- **Research object:** modul `kafe.py` (logika bisnis) dan `gui_kafe.py` (tampilan) pada proyek Sistem Manajemen Kafe.
- **Operating condition / constraints:** proyek skala kecil, 4 peran nyata, data JSON lokal, satu mesin Windows/CPython 3.14.7; beban sintetis 8000 objek per putaran; tanpa server atau basis data.
- **Engineering harm:** duplikasi pemilihan peran di tiga tempat, aturan penilaian hardcode +25/100, dan `laporan()`/`operasional()` mencetak langsung sehingga GUI memakai workaround penangkapan stdout.
- **Core method:** (i) registry `DAFTAR_PERAN` sebagai analogi Factory Method; (ii) `AturanEvaluasi` dari `data/aturan.json` sebagai analogi Strategy; (iii) `teks_laporan()`/`teks_operasional()` sebagai analogi Facade.
- **Implementation clues:** `buat_dari_form()` menyatukan jalur pembuatan; `SistemCafe.tambah_pegawai()` menyatukan penyisipan shift; `StoreManager` memakai `aturan.batas`; GUI memanggil versi teks.
- **Experiment evidence:** rasio median 4 peran 1,2247 (CI95 1,0358–1,6154; uji tanda p=0,2266); rasio posisi awal/tengah/akhir 1,1789/1,0533/0,8168 (CI95 akhir 0,7377–1,1962; p=0,5488); selisih median memori 0,07 KiB; konstruktor langsung 8→0; kesetaraan laporan/operasional/evaluasi/JSON `true`.
- **Related-work seed:** [2] memberi rancangan eksperimen before/after dan metrik kinerja; [3] memberi ide analisis struktural berbasis AST; [4] memperingatkan hasil yang saling bertentangan; [5] memberi batasan "analogi parsial".
- **Contribution candidates:** penyesuaian implementasi (bukan klaim novelti) berupa sentralisasi pembuatan objek, parameterisasi aturan, dan facade teks, disertai bukti yang mengungkap hasil negatif pada beban kecil.
- **Conclusion candidates:** penyesuaian dapat dijelaskan dan diuji ulang; keunggulan waktu tidak konsisten dan tidak signifikan; memori tidak berubah secara material; perilaku contoh tetap sama.

## Missing Evidence

- Tidak ada pengukuran pada peran nyata tambahan atau beban konkuren multi-user.
- Tidak ada uji statistik parametrik; hanya uji tanda eksak dan bootstrap CI dari 11 pasangan.
- `DatabaseJSON` masih mengakses `cafe.jadwal`/`riwayat_pecat` langsung; `parse_gaji()` masih duplikat di GUI.

## Contradictions / Risks

- Judul lama "Implementasi Pola Desain" bertentangan dengan status "analogi parsial" → judul diperbaiki.
- Klaim "lebih cepat 12 peran" bertentangan dengan CI yang melintasi 1,0 → klaim dilemahkan menjadi kecenderungan.
- Caption lama menyatakan target di akhir rantai padahal data lama memakai peran berputar → diperbaiki dengan uji posisi eksplisit.
- DOI [2] lama 404 → diganti DOI resmi `...3098`.

## Next Skill Handoff

- **Recommended next skill:** `ieee-experiment` → `ieee-figure-table` → `ieee-citation` → `ieee-reviewer` → `ieee-writing`/`ieee-polishing`.
- **Prompt-ready brief:** "Tulis ulang Bab IV dengan menyajikan rasio median beserta CI95 dan uji tanda, nyatakan hasil negatif pada 4 peran dan posisi awal secara terbuka, dan hindari klaim signifikansi pada posisi akhir."
