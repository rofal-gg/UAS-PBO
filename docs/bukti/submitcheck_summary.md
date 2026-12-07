# IEEE SubmitCheck — Ringkasan Eksekusi

Skill yang dipakai: `ieee-summarize`, `ieee-writing`/`ieee-polishing` (penerapan pada naskah), `ieee-experiment`, `ieee-figure-table`, `ieee-citation`, `ieee-reviewer`. `ieee-latex` tidak dipakai karena deliverable berupa `.docx`, bukan IEEEtran.

## Sumbu yang Terdeteksi

- Reviewer: `venue_type=generic, review_scope=full-manuscript, domain=general-engineering, strictness=harsh`.
- Experiment: `task_type=general, evidence_type=baseline+complexity+statistical+reproducibility, failure_mode=unfair-comparison+overclaimed-results+insufficient-reproducibility, stage=audit`.
- Figure/table: `visual_type=bar-chart+comparison-table, check_type=readability+accessibility+caption+evidence-mapping+statistical-presentation, failure_mode=misleading-scale+weak-caption+inconsistent-precision, stage=audit, backend=no-plot`.
- Citation: `task_type=reference-audit+citation-logic, verification_level=web-verify`.

## Temuan Utama & Tindakan

| Temuan | Severity | Tindakan |
| :--- | :--- | :--- |
| Baseline 12 peran tidak ekuivalen dan data memakai peran berputar, bukan target di akhir rantai | Critical | 12 kelas simulasi identik untuk kedua skema; uji posisi awal/tengah/akhir |
| Klaim kausal 4 peran tanpa uji statistik | Critical | Bootstrap 2000 + uji tanda eksak; narasi dibatasi menjadi kecenderungan |
| CI95 posisi akhir melintasi 1,0 | Major | Dinyatakan terbuka di Bab IV, V, dan abstrak; tidak diklaim lebih cepat |
| Gambar 4 memotong sumbu di 905 KiB | Major | Sumbu penuh 0–1000 KiB; Gambar 1–2 boxplot rentang penuh |
| Judul "Implementasi Pola Desain" bertentangan dengan status analogi | Major | Judul diubah menjadi "Penerapan Analogi Pola Desain ..." |
| DOI [2] `...16585` 404 | High | Diganti `10.12962/j20882033.v35i1.3098`, tahun 2025, halaman 1–17 |
| [6]/[7] yatim dan label versi keliru | Medium | Disisipkan di Bab III; label versi dibetulkan menjadi Python documentation, 29 Nov 2026 |

## Deliverable

- Paper: `Paper_PBO_Implementasi_Design_Pattern_Kafe_revisi2.docx` (6 gambar, 7 tabel, kode tidak disalin ke paper).
- Data: `docs/bukti/hasil_benchmark.json`.
- Skrip: `bench_kafe.py`, `buat_grafik.py`, `buat_paper.py`.
- Laporan: `research_brief.md`, `claim_evidence_matrix.md`, `reviewer_risk_report.md`, `figure_table_audit.md`, `citation_audit.md`, `submitcheck_summary.md`.

## Status Bukti

- Rasio median 4 peran 1.2247, CI95 1.0358–1.6154, p=0.2266.
- Rasio posisi awal/tengah/akhir 1.1789/1.0533/0.8168; CI95 akhir 0.7377–1.1962, p=0.5488.
- Selisih median memori 0.07 KiB dari 7 pengukuran bergantian.
- Konstruktor langsung di menu/GUI 8 → 0; kesetaraan laporan, operasional, evaluasi, dan JSON bernilai `true`.
- Kata definitif terlarang tidak ditemukan; satu kemunculan "terbukti" digunakan dalam negasi ("bukan sebagai perbedaan yang terbukti").
