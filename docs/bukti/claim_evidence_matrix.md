# Matriks Klaim–Bukti: Audit Eksperimen Implementasi Pola Desain Kafe

Detected axes: task_type=general, evidence_type=baseline+complexity+statistical+reproducibility, failure_mode=unfair-comparison+overclaimed-results+insufficient-reproducibility, stage=audit

## Sumber dan batas audit

- Angka pada matriks bersumber **hanya** dari `docs/bukti/hasil_benchmark.json`.
- Protokol pengukuran dibaca dari `docs/bukti/bench_kafe.py`.
- Klaim yang diaudit diambil dari `docs/bukti/buat_paper.py` (Judul, Abstrak, Metode III.D, Hasil IV, Kesimpulan V, Tabel I–VI).
- Audit ini **tidak** menjalankan ulang benchmark, **tidak** mengubah naskah, kode proyek, atau skrip benchmark, dan **tidak** membuat angka baru. Semua angka di bawah sudah tercatat di data mentah.

## Temuan pembuka yang mengubah penafsiran hasil

1. **Dua skema yang berbeda disatukan dalam satu narasi.** `waktu_4_peran` mengukur kode proyek nyata (`lama.buat_pegawai` vs `baru.buat_pegawai`, `bench_kafe.py:217-219`). `waktu_12_peran` mengukur dua fungsi **simulasi yang ditulis di dalam skrip benchmark** (`rantai_berurutan` vs `lookup_registry`, `bench_kafe.py:97-118`, `220-224`). Keduanya membangun objek `baru.Waiter` yang sama, sehingga yang diuji hanyalah mekanisme pemilihan kelas, bukan keseluruhan program.
2. **Kalimat naskah tidak sesuai dengan data yang diukur.** `buat_paper.py:352-354` menyatakan hasil dua belas peran "bergantung pada asumsi bahwa peran yang dicari berada di akhir rantai". Padahal `data_contoh()` menetapkan peran dengan `daftar_peran[i % len(daftar_peran)]` (`bench_kafe.py:44`), sehingga kedua belas posisi muncul **seragam**, bukan selalu di akhir. Posisi rata-rata yang diuji adalah tengah, bukan akhir; pernyataan tersebut perlu dikoreksi sebelum direviewer.
3. **Satu nilai ekstrem belum diungkap.** Pada empat peran, pengulangan ke-4 versi sesudah bernilai `8.3088` µs/objek, sementara median sesudah `1.21`. Nilai ini mendorong rata-rata sesudah menjadi `1.9375` dan simpangan `2.0469` (vs `1.0504` dan `0.2674` pada sebelum). Naskah sudah memakai median sebagai metrik utama, tetapi Tabel II tetap menampilkan rata-rata dan simpangan tanpa catatan outlier.
4. **Estimator campur.** `rasio_sesudah_per_sebelum = 1.1917` dan `0.8553` adalah **median dari rasio berpasangan**, sedangkan `penurunan rata-rata 4.22%` dihitung dari **rata-rata** (`0.8224 → 0.7877`). Keduanya sah, tetapi harus diberi label yang konsisten agar reviewer tidak menuduh pemilihan statistik yang menguntungkan.
5. **Memori hanya diukur sekali per versi.** Tidak ada pengulangan `tracemalloc`, sehingga selisih `0.07` KiB belum dapat dibedakan dari bruit pengukuran.

## Claim-evidence matrix

| Klaim (lokasi di naskah) | Required evidence | Current evidence (data nyata) | Missing experiment | Review risk |
|---|---|---|---|---|
| Empat peran: versi sesudah cenderung lebih lambat, rasio median `1.1917` (Abstrak; IV par. 1; V par. 2) | Pasangan kode nyata sebelum/sesudah, beban identik, estimator tahan outlier, interval kepercayaan, diagnosis nilai ekstrem | 11 pasangan; median sebelum `1.0528`, sesudah `1.21`; rasio median `1.1917`; rata-rata `1.0504` vs `1.9375`; simpangan `0.2674` vs `2.0469`; satu titik sesudah `8.3088`; tanpa CI | Bootstrap CI berpasangan untuk rasio median; ringkasan robust (median/simpangan absolut median); catatan dan pemeriksaan ulang titik `8.3088` | **Major** |
| Dua belas peran: rasio median `0.8553`, rata-rata turun `4.22%`, sesuai selisih kompleksitas rantai vs kamus (Abstrak; IV par. 2; V par. 2) | Beban identik, distribusi posisi peran diungkap, objek ekuivalen, CI, klaim dibatasi pada mekanisme lookup | 11 pasangan; median `0.84 → 0.5843`; rasio median `0.8553`; rata-rata `0.8224 → 0.7877` (`4.22%`); simpangan `0.2441` vs `0.3222`; kedua skema adalah simulasi di `bench_kafe.py`; peran = `i % 12` (seragam) | Sensitivitas posisi target (awal/tengah/akhir dari 12 peran); koreksi kalimat "peran di akhir rantai"; bootstrap CI; pernyataan eksplisit bahwa ini mikrobenchmark lookup | **Critical** |
| Jejak memori tidak menunjukkan perbedaan material, selisih puncak `0.07` KiB (Abstrak; IV par. 3; V par. 2) | Pengulangan terukur, variasi antarputaran, konteks platform | Satu kali `tracemalloc` per versi; puncak `909.64` vs `909.71` KiB; saat ini `909.59` vs `909.65` KiB; tanpa rentang/CI | 11 pengulangan bergantian dengan `tracemalloc`; median, min–max, dan CI selisih puncak berpasangan | **Major** |
| Struktur kode membaik: konstruktor langsung `8 → 0`, cabang `if/elif` `12 → 6`, akses internal `15 → 15` (Abstrak; IV par. 4; Tabel V) | Aturan penghitungan AST reproducible, kedua berkas tercakup, pengakuan bahwa metrik berbentuk sintaks | Tiga metrik ada di `struktur`; aturan hitung ada di `bench_kafe.py:120-164`; naskah menyebut "dihitung dari AST" tanpa predikat lengkap | Tulis predikat AST di naskah (jenis simpul, nama fungsi `menu`/`tambah_pegawai`, daftar atribut `jadwal`/`riwayat_pecat`/`_poin`) | **Minor** |
| Empat pemeriksaan kesetaraan bernilai "Ya" (Abstrak; IV par. 5; Tabel VI) | Beberapa input representatif dan cakupan yang dinyatakan | `laporan_sama`, `operasional_sama`, `evaluasi_sama`, `json_sama` semuanya `true`, masing-masing dari satu contoh uji (`cek_kesetaraan`, `bench_kafe.py:174-196`) | Variasi contoh uji: peran lain, nilai spesialisasi, dan lintasan poin yang berbeda | **Minor** |
| Aturan evaluasi benar-benar dapat diatur tanpa menyunting metode (IV par. 5; Tabel VI) | Perubahan konfigurasi yang menghasilkan keluaran berbeda | Satu uji: `kenaikan=10`, `batas=50` → poin `50`, `"Pak Anton menilai Uji poin=50 (DIPECAT)"`; nilai bawah `25`/`100` terbukti setara lewat `evaluasi_sama=true` | Satu konfigurasi pembanding dengan keluaran berbeda (mis. batas lebih tinggi) | **Minor** |
| Lingkungan pengukuran dapat diulang pembaca (Tabel I; Metode III.D) | OS+build, CPU, resolusi clock, perintah, pengaturan GC, determinisme data | Tercatat: Windows 64-bit, CPython `3.14.7`, `8000` objek, `11` putaran, instrumen; perintah ada di docstring skrip; `gc.collect()`/`gc.disable()` di `bench_kafe.py:69-75`; CPU dan clock tidak tercatat di `info` | Tambahkan `platform.platform()`, processor, dan `time.get_clock_info("perf_counter")` ke `info`; cantumkan perintah di Tabel I; nyatakan bahwa data deterministik (`i % n`) sehingga tidak perlu seed | **Major** |
| "Bukti terukur" dan kesimpulan tidak mengklaim keunggulan umum (Judul; V par. 3) | Ruang lingkup eksplisit di Abstrak dan pemisahan skema kode nyata vs simulasi | Naskah sudah membatasi klaim pada satu mesin/beban sintetis, tetapi Abstrak merangkai `1.1917` dan `0.8553` tanpa menyatakan bahwa yang pertama dari kode proyek dan yang kedua dari simulasi lookup | Satu paragraf pembeda skema di Abstrak/Metode dan penegasan bahwa hasil berlaku pada konfigurasi yang diuji | **Major** |

## Prioritas perbaikan (diurutkan berdasarkan dampak reviewer)

1. **Tutup celah perbandingan tidak adil pada skenario 12 peran (Critical).** Jalankan eksperimen posisi (a) di bawah, lalu perbaiki kalimat `buat_paper.py:352-354`: ganti "peran berada di akhir rantai" dengan pernyataan bahwa data menguji distribusi seragam `i % 12`, dan laporkan hasil per posisi sebagai batas atas/bawah. Ini sekaligus menjawab keberatan bahwa kecepatan kamus hanya muncul karena target sengaja diletakkan di akhir.
2. **Tutup celah statistik (Major).** Hitung CI bootstrap berpasangan (b) untuk kedua skenario, dan tampilkan di samping `1.1917` dan `0.8553`. Jangan menyimpulkan arah efek sebelum CI diketahui; jika CI masih mencakup 1, pertahankan kata "cenderung/teramati", bukan "menurunkan/meningkatkan".
3. **Tutup celah memori (Major).** Ulangi `tracemalloc` (c) agar selisih `0.07` KiB dapat dinilai terhadap variasi pengukuran. Jika rentang antarputaran lebih besar dari selisih itu, nyatakan bahwa selisih berada di dalam bruit, bukan sekadar "tidak terlihat perbedaan material".
4. **Perbaiki keterangan lingkungan dan skema (Major, murah).** Lengkapi Tabel I dengan CPU, build OS, resolusi `perf_counter`, perintah `py -3.14 docs/bukti/bench_kafe.py`, dan `gc.disable()`; tegaskan di Metode bahwa skema 12 peran adalah simulasi lookup, bukan eksekusi kode proyek.
5. **Rapikan metrik minor (Minor).** Tulis definisi predikat AST, samakan label estimator (median vs rata-rata), tambah 2–3 variasi contoh uji kesetaraan dan satu konfigurasi Strategy pembanding.

## Eksperimen kecil yang dapat ditutup dengan Python stdlib

### (a) Sensitivitas posisi peran — menutup unfair-comparison

- **Tujuan:** membuktikan apakah keunggulan `0.8553` bergantung pada posisi target di dalam rantai 12 peran.
- **Desain:** pakai ulang `rantai_berurutan()` dan `lookup_registry()` dari `bench_kafe.py` tanpa mengubah berkas itu. Ganti pembangkit data: pada tiga kondisi terpisah, semua 8000 objek memakai satu peran tetap yang berada di posisi ke-1 (`Waiter`), ke-7 (`Supervisor`), dan ke-12 (`Intern`) dari `peran_skenario_loop`. Jaga `registry12` tetap memetakan ke `baru.Waiter` dengan `spes=None` agar objek yang dibangun identik di kedua skema.
- **Protokol:** 11 putaran bergantian, `gc.collect()`, `gc.disable()`, `time.perf_counter()`, `us_per_objek = (akhir-awal)*1e6/8000` — sama persis dengan `ukur_waktu_berpasangan()`.
- **Laporan:** median rasio sesudah/sebelum per posisi + CI dari (b), berdampingan dengan `0.8553` (distribusi seragam). Jangan mengisi angka sebelum dijalankan; bandingkan arah dan besarnya apa adanya.
- **Perubahan naskah:** koreksi kalimat posisi dingin di IV par. 2 dan tambah satu kalimat di Metode III.D bahwa distribusi yang diuji adalah `i % 12`.

### (b) Bootstrap CI dari pengulangan berpasangan — menutup celah statistik

- **Tujuan:** mengukur ketidakpastian `1.1917` dan `0.8553` tanpa asumsi distribusi normal, memanfaatkan array `pasangan` yang sudah ada (11 pasangan per skenario).
- **Desain:** dengan `random.Random(seed)` (stdlib), resample 11 indeks dengan penggantian sebanyak `B = 10000`; untuk setiap resample hitung `median(y_i / x_i)` dari pasangan `(sebelum, sesudah)`, sesuai definisi `rasio_sesudah_per_sebelum` di `bench_kafe.py:77-79`. Ambil persentil ke-2,5 dan ke-97,5 sebagai CI 95%.
- **Tambahan untuk empat peran:** laporkan juga median dan simpangan absolut median, serta tandai eksplisit pasangan yang memuat `8.3088` sebagai pengamatan ekstrem; jangan menghapusnya tanpa alasan yang terdokumentasi.
- **Laporan:** dua CI (satu per skenario), persentase resample yang mediannya berada di atas/bawah 1,0, dan pernyataan apakah simpulan "cenderung lebih lambat/lebih cepat" masih bertahan. Semua angka diambil dari hasilkomputasi, bukan dugaan.

### (c) Pengukuran memori berulang — menutup klaim "tanpa perbedaan material"

- **Tujuan:** menilai apakah selisih puncak `0.07` KiB (`909.64` vs `909.71`) melebihi variasi pengukuran.
- **Desain:** panggil `ukur_memori()` 11 kali bergantian untuk `lama.buat_pegawai` dan `baru.buat_pegawai` pada `data4` yang sama; setiap pemanggilan melakukan `gc.collect()`, `tracemalloc.start()`, membangun 8000 objek, membaca `(saat_ini, puncak)`, lalu `tracemalloc.stop()` dan `del objek` seperti `bench_kafe.py:84-94`.
- **Laporan:** median/min/max `puncak_kib` dan `saat_ini_kib` per versi, median selisih berpasangan + CI bootstrap, dan pernyataan apakah selisih berada di dalam rentang variasi. Catat bahwa `tracemalloc` hanya melacak alokasi Python, bukan memori native.
- **Perubahan naskah:** ganti Tabel IV dengan ringkasan berulang bila tersedia; bila tidak, tambahkan kalimat bahwa angka Tabel IV adalah satu pengukuran dan belum dapat dibedakan dari bruit.

## Klaim yang perlu disempitkan sebelum direviewer

- " Penurunan rata-rata sebesar 4.22% " → sebut sebagai penurunan **rata-rata** pada simulasi lookup dengan distribusi peran seragam; jangan disandingkan secara implisit dengan rasio **median** `0.8553` sebagai satu ukuran.
- " Sesuai dengan perbedaan kompleksitas " → nyatakan sebagai konsistensi dengan kompleksitas rantai vs kamus pada beban ini, bukan pembuktian umum.
- " Tidak terlihat perbedaan material " → sebelum (c) selesai, sebut sebagai hasil satu kali pengukuran pada beban 8000 objek.
- " Bukti terukur " pada judul → aman selama Metode secara eksplisit membedakan kode proyek nyata (4 peran) dari simulasi mekanisme lookup (12 peran).

## Status Perbaikan Setelah Audit (diterapkan)

- Uji posisi peran ditambahkan: awal/tengah/akhir = 1.1789/1.0533/0.8168,CI95 akhir 0.7377–1.1962, p=0.5488.
- Bootstrap 2000 resample (benih 20261129) dan uji tanda dua sisi eksak ditambahkan ke `hasil_benchmark.json` dan ke Bab IV.
- Memori diukur 7 kali bergantian; median 909.64 vs 909.71 KiB, selisih 0.07 KiB; Tabel IV kini memuat kisaran.
- Tabel I kini memuat CPU, sistem, resolusi perf_counter, perintah, periode gc, dan determinisme data.
- Estimator diseragamkan: rasio median dipakai sebagai metrik utama di seluruh tabel dan narasi.
- Predikat metrik AST didefinisikan eksplisit di Bab III dan V.

## Batasan audit

Matriks ini menilai kecukupan bukti, bukan kebenaran implementasi pola desain. Tidak ada benchmark yang dijalankan ulang, tidak ada angka yang diestimasi, dan tidak ada berkas proyek yang diubah oleh audit ini.
