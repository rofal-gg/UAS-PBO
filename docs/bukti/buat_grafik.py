"""Buat gambar bukti dari data hasil_benchmark.json (bukan data rekaan).

Versi revisi: render 2x untuk >=300 dpi, skala penuh pada memori, boxplot
untuk distribusi waktu, serta gambar sensitivitas posisi peran.
"""

import json
import statistics
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BUKTI = Path(__file__).resolve().parent
HASIL = json.loads((BUKTI / "hasil_benchmark.json").read_text(encoding="utf-8"))

S = 2
W, H = 960 * S, 520 * S
PUTIH = (255, 255, 255)
HITAM = (25, 35, 50)
ABU = (110, 125, 145)
GRID = (220, 227, 235)
SEBELUM = (31, 63, 102)
SESUDAH = (201, 168, 106)
MERAH = (158, 43, 37)


class ScaledDraw:
    """Wrapper agar semua koordinat memakai koordinat logika 960x520."""

    def __init__(self, draw, skala):
        self.d = draw
        self.s = skala

    def _xy(self, xy):
        return tuple(v * self.s for v in xy)

    def line(self, xy, **kw):
        if "width" in kw:
            kw["width"] = max(1, int(kw["width"] * self.s))
        self.d.line(self._xy(xy), **kw)

    def rectangle(self, xy, **kw):
        self.d.rectangle(self._xy(xy), **kw)

    def text(self, xy, teks, **kw):
        self.d.text(self._xy(xy), teks, **kw)

    def textlength(self, teks, font=None):
        return self.d.textlength(teks, font=font) / self.s


def fon(ukuran, tebal=False):
    nama = "arialbd.ttf" if tebal else "arial.ttf"
    for base in ("C:/Windows/Fonts/", ""):
        try:
            return ImageFont.truetype(base + nama, ukuran * S)
        except OSError:
            continue
    return ImageFont.load_default()


def kanvas(judul, subjudul=""):
    im = Image.new("RGB", (W, H), PUTIH)
    d = ScaledDraw(ImageDraw.Draw(im), S)
    d.text((34, 20), judul, fill=HITAM, font=fon(22, True))
    if subjudul:
        d.text((34, 54), subjudul, fill=ABU, font=fon(15))
    return im, d


def sumbu(d, x0, x1, y0, y1, vmin, vmax, satuan, langkah=5, desimal=2):
    d.line((x0, y0, x1, y0), fill=HITAM, width=2)
    d.line((x0, y0, x0, y1), fill=HITAM, width=2)
    for i in range(langkah + 1):
        v = vmin + (vmax - vmin) * i / langkah
        y = y1 - (y1 - y0) * i / langkah
        d.line((x0, y, x1, y), fill=GRID, width=1)
        teks = ("%." + str(desimal) + "f") % v
        d.text((x0 - 12 - d.textlength(teks, font=fon(13)), y - 8), teks, fill=ABU, font=fon(13))
    d.text((x0 - 4, y0 - 34), satuan, fill=ABU, font=fon(13))


def legend(d, x, y):
    d.rectangle((x, y, x + 16, y + 12), fill=SEBELUM)
    d.text((x + 22, y - 3), "Sebelum", fill=HITAM, font=fon(14))
    d.rectangle((x + 130, y, x + 146, y + 12), fill=SESUDAH)
    d.text((x + 152, y - 3), "Sesudah", fill=HITAM, font=fon(14))


def label_nilai(d, x, y, teks):
    d.text((x - d.textlength(teks, font=fon(14, True)) / 2, y), teks, fill=HITAM, font=fon(14, True))


def batang(d, x, y0, y1, vmin, vmax, nilai, warna, label, sd=None, desimal=2):
    tinggi = max(2, (y1 - y0) * (nilai - vmin) / (vmax - vmin))
    y = y1 - tinggi
    lebar = 132
    d.rectangle((x, y, x + lebar, y1), fill=warna)
    if sd is not None:
        yatas = y1 - (y1 - y0) * (min(nilai + sd, vmax) - vmin) / (vmax - vmin)
        ybawah = y1 - (y1 - y0) * (max(nilai - sd, vmin) - vmin) / (vmax - vmin)
        d.line((x + lebar // 2, yatas, x + lebar // 2, ybawah), fill=HITAM, width=2)
        d.line((x + lebar // 2 - 8, yatas, x + lebar // 2 + 8, yatas), fill=HITAM, width=2)
        d.line((x + lebar // 2 - 8, ybawah, x + lebar // 2 + 8, ybawah), fill=HITAM, width=2)
    label_nilai(d, x + lebar / 2, y - 42, ("%." + str(desimal) + "f") % nilai)
    d.text((x + lebar / 2 - d.textlength(label, font=fon(15)) / 2, y1 + 10), label, fill=HITAM, font=fon(15))


def kotak(d, x, y0, y1, vmin, vmax, nilai, warna, label):
    """Boxplot sederhana: Q1, median, Q3, serta whisker minimum-maksimum."""
    urut = sorted(nilai)
    n = len(urut)

    def kuartil(q):
        pos = (n - 1) * q
        lo = int(pos)
        hi = min(lo + 1, n - 1)
        return urut[lo] + (urut[hi] - urut[lo]) * (pos - lo)

    def yd(v):
        return y1 - (y1 - y0) * (min(max(v, vmin), vmax) - vmin) / (vmax - vmin)

    lebar = 132
    q1, med, q3 = kuartil(0.25), kuartil(0.5), kuartil(0.75)
    d.line((x + lebar / 2, yd(urut[0]), x + lebar / 2, yd(urut[-1])), fill=HITAM, width=2)
    d.line((x + lebar / 2 - 24, yd(urut[0]), x + lebar / 2 + 24, yd(urut[0])), fill=HITAM, width=2)
    d.line((x + lebar / 2 - 24, yd(urut[-1]), x + lebar / 2 + 24, yd(urut[-1])), fill=HITAM, width=2)
    d.rectangle((x, yd(q3), x + lebar, yd(q1)), fill=warna)
    d.line((x, yd(med), x + lebar, yd(med)), fill=PUTIH, width=3)
    label_nilai(d, x + lebar / 2, yd(med) - 44, "%.3f" % med)
    d.text((x + lebar / 2 - d.textlength(label, font=fon(15)) / 2, y1 + 10), label, fill=HITAM, font=fon(15))


def gambar_waktu(nama_file, judul, subjudul, data, footer):
    im, d = kanvas(judul, subjudul)
    a = [p[0] for p in data["pasangan"]]
    b = [p[1] for p in data["pasangan"]]
    vmax = math_ceil(max(a + b) * 1.12)
    sumbu(d, 120, 830, 140, 430, 0, vmax, "us/objek", langkah=5, desimal=2)
    legend(d, 660, 96)
    kotak(d, 250, 140, 430, 0, vmax, a, SEBELUM, "Sebelum")
    kotak(d, 570, 140, 430, 0, vmax, b, SESUDAH, "Sesudah")
    d.text((200, 470), footer, fill=ABU, font=fon(13))
    im.save(BUKTI / nama_file)
    print(" tersimpan", nama_file)


def math_ceil(x):
    return float(int(x) + (1 if x % 1 else 0))


def gambar_rasio():
    im, d = kanvas("Rasio Median Waktu Sesudah terhadap Sebelum",
                   "Batang dimulai dari nol; garis merah menandai rasio 1,0")
    r4 = HASIL["waktu_4_peran"]["rasio_sesudah_per_sebelum"]
    r12 = HASIL["waktu_12_peran"]["rasio_sesudah_per_sebelum"]
    ci12 = HASIL["sensitivitas_posisi"]["akhir"]["ukuran"]["ci95_rasio"]
    vmax = 1.6
    sumbu(d, 120, 830, 140, 430, 0, vmax, "rasio", langkah=4, desimal=1)
    yr = 430 - 290 * (1.0 / vmax)
    for x in range(120, 830, 18):
        d.line((x, yr, x + 9, yr), fill=MERAH, width=2)
    d.text((800, yr - 42), "1,0", fill=MERAH, font=fon(14, True))
    batang(d, 250, 140, 430, 0, vmax, r4, SEBELUM, "4 peran", desimal=3)
    batang(d, 570, 140, 430, 0, vmax, r12, SESUDAH, "12 peran (akhir)", desimal=3)
    d.text((430, 470), "CI95 12 peran (akhir): %.3f–%.3f; n=%d pasangan." %
           (ci12["ci95_rendah"], ci12["ci95_tinggi"], HASIL["info"]["pengulangan"]),
           fill=ABU, font=fon(13))
    im.save(BUKTI / "gambar3_rasio.png")
    print(" tersimpan gambar3_rasio.png")


def gambar_memori():
    im, d = kanvas("Jejak Memori Puncak saat Membangun Objek",
                   "Sumbu Y penuh dari nol; angka di atas batang adalah median dari 7 pengukuran")
    a = HASIL["memori"]["sebelum"]["median_kib"]
    b = HASIL["memori"]["sesudah"]["median_kib"]
    vmax = 1000
    sumbu(d, 120, 830, 140, 430, 0, vmax, "KiB", langkah=5, desimal=0)
    legend(d, 660, 96)
    batang(d, 250, 140, 430, 0, vmax, a, SEBELUM, "Sebelum", desimal=2)
    batang(d, 570, 140, 430, 0, vmax, b, SESUDAH, "Sesudah", desimal=2)
    d.text((280, 470), "Selisih median: %.2f KiB (dari data mentah)." %
           HASIL["ringkasan"]["selisih_median_memori_kib"], fill=ABU, font=fon(13))
    im.save(BUKTI / "gambar4_memori.png")
    print(" tersimpan gambar4_memori.png")


def gambar_struktur():
    im, d = kanvas("Metrik Struktural Berbasis AST",
                   "Jumlah simpul pada kafe.py dan gui_kafe.py, sebelum dan sesudah")
    s = HASIL["struktur"]
    pasangan = [
        ("if/elif peran", s["if_pemilihan_peran"]["sebelum"], s["if_pemilihan_peran"]["sesudah"]),
        ("konstruktor", s["konstruktor_langsung_di_menu_dan_gui"]["sebelum"],
         s["konstruktor_langsung_di_menu_dan_gui"]["sesudah"]),
    ]
    sumbu(d, 120, 830, 140, 430, 0, 14, "jumlah", langkah=7, desimal=0)
    legend(d, 660, 96)
    for i, (label, a, b) in enumerate(pasangan):
        x = 220 + i * 360
        batang(d, x, 140, 430, 0, 14, a, SEBELUM, label, desimal=0)
        batang(d, x + 140, 140, 430, 0, 14, b, SESUDAH, " ", desimal=0)
    d.text((250, 470), "Sisa enam cabang if/elif berada pada logika spesialisasi formulir.",
           fill=ABU, font=fon(13))
    im.save(BUKTI / "gambar5_struktur.png")
    print(" tersimpan gambar5_struktur.png")


def gambar_posisi():
    im, d = kanvas("Sensitivitas terhadap Posisi Peran dalam Rantai",
                   "Target ditempatkan di awal, tengah, dan akhir dari dua belas peran")
    data = HASIL["sensitivitas_posisi"]
    nilai = [data[k]["ukuran"]["rasio_sesudah_per_sebelum"] for k in ("awal", "tengah", "akhir")]
    vmax = 1.6
    sumbu(d, 120, 830, 140, 430, 0, vmax, "rasio", langkah=4, desimal=1)
    yr = 430 - 290 * (1.0 / vmax)
    for x in range(120, 830, 18):
        d.line((x, yr, x + 9, yr), fill=MERAH, width=2)
    d.text((800, yr - 42), "1,0", fill=MERAH, font=fon(14, True))
    for i, k in enumerate(("awal", "tengah", "akhir")):
        batang(d, 170 + i * 250, 140, 430, 0, vmax, nilai[i],
               SEBELUM if i < 2 else SESUDAH, k, desimal=3)
    d.text((250, 470), "Rasio < 1 berarti sesudah lebih cepat; CI95 posisi akhir melintasi 1,0.",
           fill=ABU, font=fon(13))
    im.save(BUKTI / "gambar6_posisi.png")
    print(" tersimpan gambar6_posisi.png")


def main():
    gambar_waktu("gambar1_waktu4.png", "Waktu Pembuatan Objek pada Empat Peran",
                 "Median, kuartil, dan rentang dari 11 pasangan pengulangan",
                 HASIL["waktu_4_peran"],
                 "Kotak = Q1–Q3; garis tengah = median; whisker = minimum–maksimum.")
    gambar_waktu("gambar2_waktu12.png", "Waktu Pembuatan Objek pada Dua Belas Peran (Posisi Akhir)",
                 "Rantai berurutan dibandingkan dengan pencarian kamus",
                 HASIL["waktu_12_peran"],
                 "Kedua skema membangun kelas yang sama; hanya jalur pemilihannya yang berbeda.")
    gambar_rasio()
    gambar_memori()
    gambar_struktur()
    gambar_posisi()


if __name__ == "__main__":
    main()
