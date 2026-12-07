# Cara Verifikasi Bukti (untuk Dosen / Pembimbing)

Dokumen ini menjelaskan cara membuka dan mengulang bukti hasil running yang disimpan di
`docs/bukti/`. Seluruh angka di paper `Paper_PBO_Implementasi_Design_Pattern_Kafe_revisi4.docx`
berasal dari eksekusi benchmark yang log mentahnya disimpan di `log_benchmark_mentah.txt`.

## 1. Rantai Asal Bukti

```
bench_kafe.py  --(dijalankan)-->  hasil_benchmark.json  --(dibaca)-->  buat_grafik.py  -->  gambar1..6.png
                                          |
                                          +-->  buat_paper.py  -->  Paper_..._revisi4.docx
```

- `log_benchmark_mentah.txt`: timestamp, perintah, interpreter, platform, hash skrip, seluruh
  stdout benchmark, kode keluar, dan hash JSON akhir.
- `log_konsol_kafe.txt`: keluaran nyata program `kafe.py` saat menu 4 → 2 → 7 dijalankan.
- `log_screenshot_gui.txt` + `screenshot_gui_kafe.png`: jendela PyQt6 yang benar-benar berjalan.
- `log_pembuatan_gambar.txt`, `log_pembuatan_paper.txt`: log saat gambar dan paper dibangkitkan.
- `MANIFEST_SHA256.txt`: hash semua artefak di atas.

## 2. Cara Membuka Bukti Tanpa Menjalankan Ulang

```powershell
Get-Content docs\bukti\log_benchmark_mentah.txt -Encoding UTF8
Get-Content docs\bukti\log_konsol_kafe.txt -Encoding UTF8
Get-Content docs\bukti\log_screenshot_gui.txt -Encoding UTF8
```

Buka `docs\bukti\screenshot_gui_kafe.png` dengan viewer gambar, dan buka
`Paper_PBO_Implementasi_Design_Pattern_Kafe_revisi4.docx` dengan Word.

## 3. Cara Mengulang Eksekusi (opsional)

Dari direktori proyek:

```powershell
py -3.14 docs\bukti\bench_kafe.py
py -3.14 docs\bukti\buat_grafik.py
py -3.14 docs\bukti\buat_paper.py
py -3.14 docs\bukti\jalankan_kafe.py
py -3.14 docs\bukti\screenshot_gui.py
```

Atau gunakan pembungkus yang sekaligus menulis log baru:

```powershell
py -3.14 docs\bukti\jalankan_bukti.py bench
py -3.14 docs\bukti\jalankan_bukti.py grafik
py -3.14 docs\bukti\jalankan_bukti.py paper
```

Catatan penting:
- Menjalankan ulang `bench_kafe.py` akan **menimpa** `hasil_benchmark.json`. Salinan sebelum
  eksekusi terakhir tersimpan sebagai `hasil_benchmark_sebelum_ulang.json`.
- Angka dapat berubah karena penjadwalan CPU/system noise. Itulah sebabnya paper memakai median
  rasio, CI95 bootstrap, dan uji tanda, bukan satu angka tunggal.
- `jalankan_kafe.py` menyalin `kafe.py` dan `data/karyawan.json` ke direktori sementara, sehingga
  data asli proyek tidak berubah.
- `screenshot_gui.py` memakai interpreter PyQt6 di
  `C:\Users\achsony\Documents\Pemrograman Dekstop\venv39\Scripts\pythonw.exe`. Jika jendela tidak
  muncul, kegagalan dicatat di log dan tidak ada gambar pengganti yang dibuat.

## 4. Cara Cek Integritas Hash

```powershell
Get-Content docs\bukti\MANIFEST_SHA256.txt -Encoding UTF8
Get-FileHash -Algorithm SHA256 docs\bukti\hasil_benchmark.json
Get-FileHash -Algorithm SHA256 Paper_PBO_Implementasi_Design_Pattern_Kafe_revisi4.docx
```

Nilai `Get-FileHash` harus sama dengan nilai pada manifest. Jika `.docx` sedang dibuka Word,
file `~$...docx` yang muncul di folder adalah file kunci sementara Word, bukan artefak bukti.

## 5. Apa yang Bukan Bukti

- Grafik adalah visualisasi dari data hasil pengukuran, bukan tangkapan layar alat ukur eksternal.
- Tidak ada JMeter, tidak ada pengukuran produksi, dan tidak ada verifikasi pihak ketiga.
- Screenshot GUI membuktikan aplikasi berjalan, bukan membuktikan angka benchmark; angka benchmark
  dibuktikan oleh log eksekusi dan JSON mentah.
