# Narasi Presentasi — Penerapan Analogi Pola Desain pada Sistem Manajemen Kafe

Panduan bicara untuk 14 slide di `Presentasi_PBO_Implementasi_Design_Pattern_Kafe.pptx`.
Alokasi ~40–60 detik per slide, total 10–12 menit. Tanda `[Tunjukkan: …]` berarti buka file itu
di Explorer / editor saat kalimat itu diucapkan.

---

## Slide 1 — Judul

"Selamat pagi, kami menyampaikan hasil proyek Pemrograman Berorientasi Objek tentang penerapan
analogi pola desain pada sistem manajemen kafe. Yang kami bandingkan bukan teori, melainkan kode
nyata sebelum dan sesudah penyesuaian, berikut bukti yang diukur. Kata 'analogi' di judul kami
jaga sampai akhir: tiga penyesuaian ini meniru maksud Factory Method, Strategy, dan Facade, tanpa
mengklaim implementasi formal Gang of Four."

## Slide 2 — Garis Besar

"Alur presentasi tujuh langkah. Kami mulai dari tiga masalah di kode lama, lalu acuan yang dipakai,
proses penyusunan sampai audit, tiga penyesuaian implementasi, metode eksperimen, hasil, bukti
eksekusi, dan ditutup kontribusi serta batasan. Fokus kami ada di dua titik tengah: bagaimana
kode diubah dan seberapa jauh perubahan itu terbukti."

## Slide 3 — Latar Belakang

"Tiga titik yang ingin kami perbaiki. Pertama, pembuatan objek tersebar: rantai if/elif memilih
peran di `buat_pegawai()`, kembali ditulis di `menu()`, dan kembali lagi di `gui_kafe.py`.
Dampaknya, peran baru harus disentuh di tiga tempat. Kedua, aturan penilaian kaku: kenaikan plus
25 dan batas 100 tertanam sebagai literal di `StoreManager`, sehingga mengubah bobot berarti
menyunting kode. Ketiga, laporan mencetak langsung ke layar, jadi GUI perlu `tangkap_cetak()` untuk
memindahkan stdout ke penyangga."
`[Tunjukkan: docs/kode_sebelum/kafe.py:70-86 dan :298-307; docs/kode_sebelum/gui_kafe.py:310]`

## Slide 4 — Landasan

"Lima acuan membentuk cara kerja kami. GoF memberi kerangka konsep tiga pola. Rochimah dkk. memberi
rancangan before/after dan kebiasaan mencatat metrik kinerja, meski beban kami berbeda: objek
Python lokal, bukan HTTP enterprise. Hsu dkk. memberi ide memakai AST sebagai bukti struktural;
metode dependency penuhnya tidak kami reproduksi. Wedyan dan Abufakher memberi alasan untuk
berbahasa deskriptif: hasil evaluasi pola desain di literatur saling bertentangan. Paper lama
proyek kami pakai sebagai pembanding lokal. Yang kami pinjam dari jurnal bukan angka hasilnya,
melainkan cara mengukur dan disiplin membaca bukti. Kode registry, AturanEvaluasi, dan facade
teks kami tulis sendiri berdasarkan definisi GoF [1], bukan disalin dari jurnal."

## Slide 5 — Proses Penyusunan

"Tujuh tahap. Review paper lama, pencarian acuan dengan DOI terverifikasi, implementasi tiga
penyesuaian, benchmark berpasangan, audit IEEE memakai enam skill, revisi, lalu bukti eksekusi.
Audit mengubah hasil, bukan sekadar kosakata: baseline dua belas peran dibuat ekuivalen, klaim
kausal dibekali uji statistik, sumbu grafik memori diperpanjang, dan judul diturunkan dari
'Implementasi' menjadi 'Penerapan Analogi'."

## Slide 6 — Implementasi

"Tiga penyesuaian, satu per satu. A, pendaftar peran: `DAFTAR_PERAN` di `kafe.py` memetakan nama
peran ke pasangan kelas dan spesialisasi bawaan, sehingga `buat_pegawai()` cukup satu pencarian
kamus. Menu dan GUI sama-sama lewat `buat_dari_form()`. B, aturan evaluasi: `AturanEvaluasi`
membaca `data/aturan.json`, dengan nilai awal tetap 25 dan 100 supaya perilaku contoh tidak
berubah. C, facade teks: `teks_laporan()` dan `teks_operasional()` mengembalikan string; metode
lama tetap mencetak, GUI memanggil versi teks, dan `tangkap_cetak()` bisa dihapus."
`[Tunjukkan: kafe.py:5-27, :97-123, :209-233; gui_kafe.py:727-729; data/aturan.json]`

## Slide 7 — Perbedaan Kode

"Slide ini memperlihatkan kode lama dan kode baru berdampingan, kolom per kolom. Di kolom A,
`buat_pegawai()` dulu berhenti di `if r == 'Baker'`, `elif r == 'Kasir'`, dan seterusnya; pola itu
diulang di `menu()` dan di GUI. Sekarang `DAFTAR_PERAN` menyimpan pemetaan nama peran ke kelas dan
spesialisasi, sehingga pemilihannya cukup satu pencarian kamus. Kolom B, dulu `+25` dan `100`
tertulis langsung di dalam `evaluasi()`; sekarang keduanya datang dari `AturanEvaluasi` yang dibaca
dari `data/aturan.json`. Kolom C, dulu GUI menangkap `print()` lewat `StringIO`; sekarang GUI
memanggil `teks_laporan()` yang mengembalikan string, sementara metode lama tetap mencetak."
`[Tunjukkan: kafe.py:97-123, :5-27, :209-233; docs/kode_sebelum/kafe.py:70-86]`

## Slide 8 — Dasar dan Dampak

"Baris merah di slide sebelumnya dijawab di sini. Registry dipilih karena duplikasi if/elif muncul
di tiga tempat dan GoF [1] meletakkan keputusan kelas konkret di satu titik; dampaknya,
konstruktor langsung turun dari delapan ke nol dan cabang dari dua belas ke enam. Aturan evaluasi
dipindah karena literal menyulitkan penyesuaian dan Strategy [1] memisahkan aturan dari objek;
dampaknya, bobot dapat diatur dari JSON dan uji 10/50 menghasilkan poin 50 plus DIPECAT. Facade
teks dipakai karena `tangkap_cetak()` mengikat GUI ke `print()` dan Facade [1] menyederhanakan
akses; dampaknya, pembantu penangkap keluaran hilang dan empat pemeriksaan kesetaraan tetap sama.
Cara menilainya mengikuti [2] untuk rancangan, [3] untuk AST, dan [4] untuk disiplin deskriptif.
Hasilnya tetap jujur: waktu tidak signifikan, memori hampir sama, dan akses internal 15 ke 15
belum membaik."

## Slide 9 — Metode Eksperimen

"Pengukuran memakai CPython 3.14.7 di Windows 11, delapan ribu objek per putaran, sebelas pasangan
waktu, tujuh pengukuran memori, dan dua ribu resample bootstrap berbenih tetap. Kedua versi
dijalankan bergantian setiap putaran supaya drift CPU tertutupi. Keadilan baseline dijaga oleh
dua belas kelas simulasi identik untuk kedua skema; target ditempatkan di awal, tengah, dan akhir
rantai. Metrik utama memakai median rasio, interval kepercayaan, uji tanda, puncak memori, dan
hitung simpul AST."

## Slide 10 — Hasil A: Waktu

"Empat peran menghasilkan rasio median 1,1641 dengan interval 0,6789 sampai 1,5510 dan uji tanda
p = 1,0. Arahnya melambat pada pengamatan ini, tetapi intervalnya melintasi 1,0. Untuk dua belas
peran, rasio posisi awal 1,2707, tengah 1,0009, akhir 0,9711; interval posisi akhir 0,6000 sampai
1,3963 tetap melintasi 1,0. Kami membaca ini sebagai kecenderungan, bukan perbedaan yang terbukti.
Ringkasnya, keunggulan waktu tidak selalu muncul, dan itu kami laporkan apa adanya."

## Slide 11 — Hasil B: Memori, Struktur, Kesetaraan

"Selisih median memori puncak 0,07 KiB, terlalu kecil untuk dibaca sebagai perbedaan material.
Struktur kode bergerak: pemanggilan konstruktor langsung di menu dan GUI turun dari delapan ke nol,
cabang if/elif pemilihan peran turun dari dua belas ke enam, sementara akses atribut internal
tetap lima belas. Empat pemeriksaan kesetaraan memberi hasil sama untuk laporan, operasional,
evaluasi, dan JSON. Uji terpisah dengan kenaikan 10 dan batas 50 menghasilkan poin 50 dan pesan
pemecatan, sehingga bobot benar-benar dapat diatur dari luar metode."

## Slide 12 — Bukti Hasil Running

"Yang bisa ditunjukkan langsung. `screenshot_gui_kafe.png` merekam jendela PyQt6 saat aplikasi
berjalan dengan data terbaca dari `karyawan.json`. `log_benchmark_mentah.txt` menyimpan timestamp,
perintah, interpreter, hash skrip, dan seluruh keluaran benchmark. `log_konsol_kafe.txt` berisi
eksekusi nyata `kafe.py` dengan input menu 4, lalu 2, lalu 7. `MANIFEST_SHA256.txt` memuat hash
artefak, dan `CARA_VERIFIKASI.md` memberi prosedur pengulangannya."
`[Tunjukkan: docs/bukti/screenshot_gui_kafe.png, log_benchmark_mentah.txt, log_konsol_kafe.txt, MANIFEST_SHA256.txt]`

## Slide 13 — Perbaikan Mutu

"Audit IEEE memberi empat temuan utama. Baseline dua belas peran yang tidak ekuivalen kami perbaiki
dengan kelas simulasi identik dan uji posisi. Klaim kausal tanpa uji statistik kami tambahi
bootstrap dan uji tanda. Sumbu memori yang dipotong di 905 KiB kami perpanjang dari nol. Judul yang
menjanjikan implementasi formal kami ubah menjadi analogi. Dua temuan lanjutan menyangkut DOI dan
kutipan `time` serta `tracemalloc` di Bab III. Hasil negatif tetap kami sertakan."

## Slide 14 — Penutup

"Kontribusi kami mencakup tiga penyesuaian yang dipahami sebagai analogi parsial, kode lengkap yang
tersimpan di direktori proyek, dan bukti yang dapat diulang. Batasannya: satu mesin, sebelas
pasangan, peran kelima sampai kedua belas simulasi, GUI tidak masuk benchmark, dan interval masih
lebar. Langkah lanjutan: perbesar sampel, uji peran nyata tambahan, jalankan GUI saat beban, dan
rapikan akses `DatabaseJSON` serta duplikasi `parse_gaji()`. Paper revisi empat, log, grafik, dan
screenshot tersedia di folder proyek. Terima kasih, kami siap menerima pertanyaan."

---

## Peta File yang Terkait

### Kode inti (versi sesudah)

| File | Peran | Baris kunci |
| --- | --- | --- |
| `kafe.py` | Logika bisnis setelah penyesuaian | `AturanEvaluasi` 5–27; `DAFTAR_PERAN` 97–102; `buat_pegawai` 105–115; `buat_dari_form` 118–123; `StoreManager.evaluasi` 160–168; `teks_operasional` 209–217; `teks_laporan` 218–229; `menu` 324–437 |
| `gui_kafe.py` | Antarmuka PyQt6 setelah penyesuaian | import 28–33; pemakaian teks 727–729; `tambah_pegawai` 780–808 |
| `data/aturan.json` | Bobot yang dapat diatur (`kenaikan`, `batas`) | 1–4 |
| `data/karyawan.json` | Data pegawai yang dibaca GUI dan CLI | — |

### Kode pembanding (versi sebelum)

| File | Peran | Baris kunci |
| --- | --- | --- |
| `docs/kode_sebelum/kafe.py` | Rantai if/elif dan literal +25/100 | `buat_pegawai` 70–86; `menu` 298–307 |
| `docs/kode_sebelum/gui_kafe.py` | `tangkap_cetak()` dan konstruktor langsung | 310; 738–739; 807–814 |

### Eksperimen dan bukti

| File | Peran |
| --- | --- |
| `docs/bukti/bench_kafe.py` | Skrip utama: konstanta 26–40, bootstrap/uji tanda 104–129, pengukuran waktu/memori 132–175, simulasi registry 178–191, metrik AST 194–238, kesetaraan 248–270, `main()` 273–373 |
| `docs/bukti/hasil_benchmark.json` | Data mentah seluruh angka; ringkasan di baris 607–635 |
| `docs/bukti/buat_grafik.py` | Pembuat Gambar 1–6 dari JSON |
| `docs/bukti/gambar1_waktu4.png` … `gambar6_posisi.png` | Enam grafik yang dipakai di paper dan slide |
| `docs/bukti/log_benchmark_mentah.txt` | Log eksekusi benchmark bertimestamp + hash skrip |
| `docs/bukti/log_konsol_kafe.txt` | Log nyata `kafe.py`, input menu 4 → 2 → 7 |
| `docs/bukti/log_screenshot_gui.txt`, `screenshot_gui_kafe.png` | Bukti GUI berjalan |
| `docs/bukti/MANIFEST_SHA256.txt` | Daftar hash artefak bukti |
| `docs/bukti/CARA_VERIFIKASI.md` | Prosedur buka dan ulang bukti |
| `docs/bukti/hasil_benchmark_sebelum_ulang.json` | Cadangan sebelum eksekusi terakhir |
| `docs/bukti/jalankan_bukti.py`, `jalankan_kafe.py`, `screenshot_gui.py` | Pembungkus eksekusi dan tangkapan layar |

### Audit dan pembangkit dokumen

| File | Peran |
| --- | --- |
| `docs/bukti/reviewer_risk_report.md` | Temuan reviewer dan tindakan perbaikan (bahan slide 11) |
| `docs/bukti/claim_evidence_matrix.md` | Pemetaan klaim ke bukti |
| `docs/bukti/figure_table_audit.md`, `citation_audit.md`, `submitcheck_summary.md`, `research_brief.md` | Laporan audit IEEE |
| `docs/bukti/buat_paper.py`, `buat_ppt.py`, `buat_manifest.py` | Pembangkit paper, slide, dan manifest |
| `Paper_PBO_Implementasi_Design_Pattern_Kafe_revisi4.docx` | Paper versi terbaru |
| `Presentasi_PBO_Implementasi_Design_Pattern_Kafe.pptx` | Slide yang dipresentasikan |

---

## Urutan Demo Live (opsional, dari direktori proyek)

```powershell
py -3.14 kafe.py                          # input: 4, 2, 7
py -3.14 docs/bukti/bench_kafe.py         # menimpa hasil_benchmark.json
py -3.14 docs/bukti/buat_grafik.py        # menyegarkan gambar 1-6
```

Jika demo live gagal atau waktu mepet, buka langsung `log_konsol_kafe.txt`,
`log_benchmark_mentah.txt`, dan `screenshot_gui_kafe.png` — ketiganya sudah menyimpan hasil
eksekusi nyata.

## Catatan Sebelum Presentasi

- Di paper `revisi4.docx`, Kesimpulan masih menulis uji tanda empat peran `p = 0,2266` (angka dari
  `hasil_benchmark_sebelum_ulang.json`), sedangkan Bab IV dan `hasil_benchmark.json` memakai
  `p = 1,0`. Slide 10 sudah memakai `1,0`. Sebaiknya angka di Kesimpulan disamakan.
- PPT sekarang 14 slide dan dibangkitkan dari `docs/bukti/buat_ppt.py`; sunting manual pada PPT
  akan hilang jika skrip dijalankan ulang.
- `docs/bukti/buat_paper.py` masih memuat kata definitif lama dan menulis ke `revisi3.docx`.
  Menjalankannya kembali akan menghasilkan naskah yang belum dibersihkan; `revisi4.docx`
  tetap dipertahankan sebagai versi terbaru.
