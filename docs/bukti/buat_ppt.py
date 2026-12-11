"""Bangkitkan PPT presentasi 14 slide dari paper revisi4 dan bukti di docs/bukti/.

Menjalankan: py -3.14 docs/bukti/buat_ppt.py
"""

import json
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

BASE = Path(__file__).resolve().parents[2]
BUKTI = BASE / "docs" / "bukti"
HASIL = json.loads((BUKTI / "hasil_benchmark.json").read_text(encoding="utf-8"))
OUTPUT = BASE / "Presentasi_PBO_Implementasi_Design_Pattern_Kafe.pptx"

R = HASIL["ringkasan"]
INFO = HASIL["info"]

NAVY = RGBColor(0x1B, 0x2F, 0x4B)
NAVY2 = RGBColor(0x24, 0x3A, 0x5E)
GOLD = RGBColor(0xC9, 0xA8, 0x6A)
SLATE = RGBColor(0x64, 0x74, 0x8B)
TEKS = RGBColor(0x1E, 0x29, 0x3B)
PUTIH = RGBColor(0xFF, 0xFF, 0xFF)
LATAR = RGBColor(0xF6, 0xF8, 0xFB)
GARIS = RGBColor(0xCB, 0xD5, 0xE1)
MERAH = RGBColor(0x9E, 0x2B, 0x25)
HIJAU = RGBColor(0x2F, 0x6B, 0x4F)

F_JUDUL = "Georgia"
F_TUBUH = "Segoe UI"
F_KODE = "Consolas"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
LEBAR = 13.333
TINGGI = 7.5
BLANK = prs.slide_layouts[6]


def warna(hexstr):
    return RGBColor.from_string(hexstr.lstrip("#"))


def kotak(slide, x, y, w, h, isi, garis=None, radius=0.10, bentuk=MSO_SHAPE.ROUNDED_RECTANGLE):
    s = slide.shapes.add_shape(bentuk, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = isi
    if garis is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = garis
        s.line.width = Pt(1)
    if bentuk == MSO_SHAPE.ROUNDED_RECTANGLE:
        try:
            s.adjustments[0] = radius
        except Exception:
            pass
    return s


def teks(slide, x, y, w, h, isi, ukuran=15, font=F_TUBUH, warna_teks=TEKS,
         tebal=False, miring=False, rata=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
         baris=1.12, margin=0):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(margin)
    tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    lines = isi.split("\n")
    for i, baris_teks in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = rata
        p.line_spacing = baris
        run = p.add_run()
        run.text = baris_teks
        run.font.name = font
        run.font.size = Pt(ukuran)
        run.font.bold = tebal
        run.font.italic = miring
        run.font.color.rgb = warna_teks
    return box


def gambar(slide, path, x, y, w, h):
    with Image.open(path) as im:
        iw, ih = im.size
    skala = min(w / iw, h / ih)
    nw, nh = iw * skala, ih * skala
    return slide.shapes.add_picture(
        str(path), Inches(x + (w - nw) / 2), Inches(y + (h - nh) / 2),
        width=Inches(nw), height=Inches(nh)
    )


def slide_baru(kicker, judul, nomor, catatan):
    slide = prs.slides.add_slide(BLANK)
    kotak(slide, 0, 0, LEBAR, TINGGI, LATAR, bentuk=MSO_SHAPE.RECTANGLE)
    kotak(slide, 0, 0, LEBAR, 1.18, NAVY, bentuk=MSO_SHAPE.RECTANGLE)
    kotak(slide, 0, 1.18, LEBAR, 0.045, GOLD, bentuk=MSO_SHAPE.RECTANGLE)
    teks(slide, 0.62, 0.17, 11, 0.25, kicker.upper(), 11, F_TUBUH, GOLD, True)
    teks(slide, 0.62, 0.45, 12.1, 0.60, judul, 25, F_JUDUL, PUTIH, True)
    kotak(slide, 0, 7.12, LEBAR, 0.38, PUTIH, bentuk=MSO_SHAPE.RECTANGLE)
    teks(slide, 0.62, 7.18, 10.5, 0.25,
         "Muhammand Ainur Rofal Achsony · Wisnu Aji Saka Pratama Putra · "
         "Sakhiy Fakhuddiin Muzaffar · Abdi Firdaus",
         9, F_TUBUH, SLATE)
    teks(slide, 12.20, 7.18, 0.55, 0.25, f"{nomor:02d}", 10, F_TUBUH, NAVY, True, rata=PP_ALIGN.RIGHT)
    slide.notes_slide.notes_text_frame.text = catatan
    return slide


def kartu(slide, x, y, w, h, judul, isi, aksen=NAVY, isi_ukuran=13):
    kotak(slide, x, y, w, h, PUTIH, GARIS)
    kotak(slide, x, y, 0.075, h, aksen, bentuk=MSO_SHAPE.RECTANGLE)
    teks(slide, x + 0.25, y + 0.18, w - 0.45, 0.35, judul, 14, F_TUBUH, aksen, True)
    teks(slide, x + 0.25, y + 0.62, w - 0.45, h - 0.78, isi, isi_ukuran, F_TUBUH, TEKS, baris=1.16)


def kpi(slide, x, y, w, h, angka, label, aksen=NAVY):
    kotak(slide, x, y, w, h, PUTIH, GARIS)
    teks(slide, x + 0.2, y + 0.16, w - 0.4, 0.55, angka, 27, F_JUDUL, aksen, True)
    teks(slide, x + 0.2, y + 0.78, w - 0.4, h - 0.9, label, 11, F_TUBUH, SLATE, baris=1.1)


def blok_kode(slide, x, y, w, h, isi, ukuran=9.5):
    kotak(slide, x, y, w, h, RGBColor(0xF3, 0xF5, 0xF8), GARIS)
    teks(slide, x + 0.12, y + 0.09, w - 0.24, h - 0.18, isi, ukuran, F_KODE, TEKS, baris=1.10)


def tabel(slide, x, y, w, h, header, baris, lebar_kolom=None, ukuran=11):
    shape = slide.shapes.add_table(len(baris) + 1, len(header), Inches(x), Inches(y), Inches(w), Inches(h))
    t = shape.table
    if lebar_kolom:
        for i, lw in enumerate(lebar_kolom):
            t.columns[i].width = Inches(lw)
    for j, htext in enumerate(header):
        c = t.cell(0, j)
        c.text = ""
        c.fill.solid()
        c.fill.fore_color.rgb = NAVY
        p = c.text_frame.paragraphs[0]
        run = p.add_run()
        run.text = str(htext)
        run.font.name = F_TUBUH
        run.font.size = Pt(ukuran)
        run.font.bold = True
        run.font.color.rgb = PUTIH
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
    for i, row in enumerate(baris, start=1):
        for j, val in enumerate(row):
            c = t.cell(i, j)
            c.text = ""
            c.fill.solid()
            c.fill.fore_color.rgb = PUTIH if i % 2 else RGBColor(0xEE, 0xF2, 0xF7)
            p = c.text_frame.paragraphs[0]
            run = p.add_run()
            run.text = str(val)
            run.font.name = F_TUBUH
            run.font.size = Pt(ukuran)
            run.font.color.rgb = TEKS
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
    return t


# ---------------------------------------------------------------- 1. Cover
s = prs.slides.add_slide(BLANK)
kotak(s, 0, 0, LEBAR, TINGGI, NAVY, bentuk=MSO_SHAPE.RECTANGLE)
kotak(s, 0.7, 0.8, 0.13, 5.9, GOLD, bentuk=MSO_SHAPE.RECTANGLE)
teks(s, 1.15, 0.95, 10.8, 0.35, "MATA KULIAH PEMROGRAMAN BERORIENTASI OBJEK", 13, F_TUBUH, GOLD, True)
teks(s, 1.15, 1.65, 11.2, 1.9,
     "Penerapan Analogi Pola Desain\npada Sistem Manajemen Kafe", 34, F_JUDUL, PUTIH, True, baris=1.08)
teks(s, 1.15, 3.75, 10.8, 0.45,
     "Komparasi kode sebelum dan sesudah disertai bukti terukur", 18, F_TUBUH, RGBColor(0xD6, 0xDE, 0xE8))
kotak(s, 1.15, 4.55, 10.6, 0.03, GOLD, bentuk=MSO_SHAPE.RECTANGLE)
teks(s, 1.15, 4.85, 10.8, 1.2,
     "Muhammand Ainur Rofal Achsony  (250411100015)\n"
     "Wisnu Aji Saka Pratama Putra  (250411100099)\n"
     "Sakhiy Fakhuddiin Muzaffar  (250411100014)\n"
     "Abdi Firdaus  (250411100018)",
     14, F_TUBUH, PUTIH, baris=1.35)
teks(s, 1.15, 6.55, 10.8, 0.3, "Program Studi Informatika · Universitas Trunojoyo Madura",
     12, F_TUBUH, RGBColor(0xB9, 0xC7, 0xD8))
s.notes_slide.notes_text_frame.text = (
    "Buka dengan menjelaskan bahwa tugas ini melanjutkan paper review lama menjadi implementasi "
    "nyata dengan bukti terukur, bukan hanya identifikasi pola desain."
)

# ---------------------------------------------------------------- 2. Agenda
s = slide_baru("Garis besar", "Alur Kerja Presentasi", 2,
               "Jelaskan urutan: masalah → acuan → proses penyusunan → implementasi → bukti → kesimpulan.")
langkah = [
    ("01", "Masalah", "Titik pembuatan objek tersebar dan aturan kaku."),
    ("02", "Acuan", "Dua jurnal + GoF sebagai dasar metode."),
    ("03", "Proses", "Review → implementasi → audit IEEE → revisi."),
    ("04", "Implementasi", "Registry, aturan, facade teks; perbedaan kode, dasar, dan dampaknya."),
    ("05", "Eksperimen", "Benchmark berpasangan + uji statistik."),
    ("06", "Bukti", "Log eksekusi, grafik, screenshot GUI."),
    ("07", "Kesimpulan", "Kontribusi, batasan, dan tindak lanjut."),
]
posisi = [(0.62, 1.55), (4.80, 1.55), (8.98, 1.55),
          (0.62, 4.05), (4.80, 4.05), (8.98, 4.05), (6.90, 5.90)]
for i, (nomer, judul, isi) in enumerate(langkah):
    x, y = posisi[i]
    if i == 6:
        x, y, w, h = 4.70, 5.85, 3.9, 1.05
    else:
        w, h = 3.9, (2.05 if i < 4 else 1.75)
    kotak(s, x, y, w, h, PUTIH, GARIS)
    teks(s, x + 0.2, y + 0.12, 0.6, 0.4, nomer, 20, F_JUDUL, GOLD, True)
    teks(s, x + 0.9, y + 0.16, w - 1.1, 0.4, judul, 15, F_TUBUH, NAVY, True)
    if i == 6:
        teks(s, x + 0.22, y + 0.57, w - 0.44, 0.38, isi, 11.5, F_TUBUH, SLATE)
    else:
        teks(s, x + 0.22, y + 0.72, w - 0.44, h - 0.85, isi, 12.5, F_TUBUH, SLATE, baris=1.14)

# ---------------------------------------------------------------- 3. Masalah
s = slide_baru("Latar belakang", "Apa yang ingin diperbaiki?", 3,
               "Tunjukkan tiga masalah konkret di kode lama yang menjadi alasan implementasi.")
kartu(s, 0.62, 1.55, 3.9, 4.9, "1 · Pembuatan objek tersebar",
      "Rantai if/elif memilih peran di buat_pegawai(), menu(), dan gui_kafe.py.\n\n"
      "Dampak: peran baru harus ditambahkan di tiga tempat; mudah tidak konsisten.",
      NAVY, 14)
kartu(s, 4.72, 1.55, 3.9, 4.9, "2 · Aturan penilaian kaku",
      "Kenaikan +25 dan batas 100 ditanam sebagai literal di StoreManager.\n\n"
      "Dampak: mengubah bobot berarti menyunting kode sumber.",
      GOLD, 14)
kartu(s, 8.82, 1.55, 3.9, 4.9, "3 · Logika tercampur tampilan",
      "laporan() dan operasional() mencetak langsung; GUI memakai tangkap_cetak().\n\n"
      "Dampak: coupling antara logika bisnis dan antarmuka.",
      MERAH, 14)

# ---------------------------------------------------------------- 4. Acuan
s = slide_baru("Landasan", "Isi Jurnal Acuan & yang Kami Ambil", 4,
               "Jelaskan per baris: apa isi jurnalnya, apa yang dipakai di paper ini, dan batasannya. "
               "[2] memberi cara ukur, [3] memberi metrik AST, [4] melarang klaim berlebih, [5] memberi masalah.")
tabel(s, 0.62, 1.52, 12.09, 4.82,
      ["Acuan", "Isi jurnal (intinya)", "Yang diambil di paper ini", "Batasan / catatan"],
      [
          ["[1] Gamma dkk. (1994)\nDesign Patterns (GoF)",
           "23 pola dalam 3 kategori: Creational, Structural, Behavioral.",
           "Kerangka konsep: Factory Method, Strategy, Facade. Klaim dibatasi sebagai 'analogi parsial'.",
           "Buku konsep, bukan bukti eksperimen."],
          ["[2] Rochimah dkk. (2025)\nIPTEK J. Technol. Sci. 35(1):1–17",
           "Studi kasus SIA; eksperimen sebelum/sesudah; metrik time behavior, resource utilization, capacity, kompleksitas (JMeter, Java Mission Control).",
           "Rancangan before/after + kebiasaan mencatat metrik kinerja dan kompleksitas.",
           "Beban kami: objek Python lokal, bukan HTTP enterprise. DOI ...3098 ( DOI lama 404 )."],
          ["[3] Hsu dkk. (2024)\nElectronics 13(8):1444",
           "Menghitung dependency program memakai AST untuk melihat perubahan kualitas saat evolusi perangkat lunak.",
           "Ide AST sebagai bukti struktural: menghitung cabang if/elif pemilihan peran dan konstruktor langsung.",
           "Metode dependency penuh tidak direproduksi; metrik kami lebih sempit."],
          ["[4] Wedyan & Abufakher (2020)\nIET Software 14(1):1–17",
           "Tinjauan 50 studi (2000–2018): efek pola desain saling bertentangan karena beda metrik, modul, dan faktor perancu.",
           "Disiplin bahasa deskriptif + pengungkapan keterbatasan; tidak mengklaim 'pasti lebih cepat'.",
           "Justru menjadi alasan memakai CI95 bootstrap dan uji tanda."],
          ["[5] Paper lama proyek + template IEEE dosen (2026)",
           "Review identifikasi pola di kafe.py tanpa ubah kode; mencatat duplikasi pembuatan objek, hardcode +25/100, dan laporan yang mencetak langsung.",
           "Daftar masalah yang diperbaiki + format IEEE: abstract, section bernomor, tabel, referensi.",
           "Sumber internal, bukan jurnal; hanya pembanding lokal."],
      ], [2.28, 3.70, 3.53, 2.58], 10.5)
teks(s, 0.62, 6.38, 12.1, 0.64,
     "Kunci: jurnal memberi cara mengukur dan disiplin bukti; kode registry/aturan/facade ditulis sendiri\n"
     "berdasarkan definisi GoF [1] — bukan disalin dari jurnal.",
     11.5, F_TUBUH, NAVY, True)

# ---------------------------------------------------------------- 5. Proses
s = slide_baru("Proses penyusunan", "Dari Review ke Paper Terverifikasi", 5,
               "Ini bagian proses: tunjukkan bahwa paper tidak langsung jadi, tetapi melewati audit dan revisi.")
proses = [
    ("1", "Review lama", "Identifikasi pola, tanpa ubah kode"),
    ("2", "Cari acuan", "2 jurnal + GoF, DOI diverifikasi"),
    ("3", "Implementasi", "3 penyesuaian di kafe.py & GUI"),
    ("4", "Benchmark", "11 pasangan + bootstrap + uji tanda"),
    ("5", "SubmitCheck", "6 skill IEEE: reviewer, experiment, dll."),
    ("6", "Revisi", "Baseline adil, sumbu grafik, klaim dilemahkan"),
    ("7", "Bukti running", "Log nyata + screenshot GUI + manifest"),
]
for i, (n, judul, isi) in enumerate(proses):
    y = 1.50 + i * 0.76
    kotak(s, 0.62, y, 0.52, 0.52, GOLD if i in (4, 6) else NAVY, radius=0.5)
    teks(s, 0.62, y + 0.07, 0.52, 0.35, n, 15, F_TUBUH, PUTIH, True, rata=PP_ALIGN.CENTER)
    teks(s, 1.38, y + 0.02, 2.7, 0.35, judul, 14, F_TUBUH, NAVY, True)
    teks(s, 4.05, y + 0.02, 8.5, 0.4, isi, 13, F_TUBUH, SLATE)
    if i < len(proses) - 1:
        kotak(s, 0.85, y + 0.53, 0.025, 0.23, GARIS, bentuk=MSO_SHAPE.RECTANGLE)

# ---------------------------------------------------------------- 6. Implementasi
s = slide_baru("Implementasi", "Tiga Penyesuaian pada Proyek", 6,
               "Jelaskan sebelum-sesudah singkat. Tekan bahwa kode lengkap ada di project, tidak di paper.")
kartu(s, 0.62, 1.55, 3.9, 4.9, "A · Registry peran",
      "SEBELUM\nif r == 'Baker': ...\nelif r == 'Kasir': ...\n\nSESUDAH\nDAFTAR_PERAN = {peran: (kelas, spes)}\n\nbuat_pegawai() jadi lookup kamus; buat_dari_form() dipakai menu & GUI.",
      NAVY, 12.5)
kartu(s, 4.72, 1.55, 3.9, 4.9, "B · Aturan evaluasi",
      "SEBELUM\npoin += 25, batas 100 (hardcode)\n\nSESUDAH\nAturanEvaluasi(kenaikan, batas)\ndibaca dari data/aturan.json\n\nDefault tetap 25/100 agar aman.",
      GOLD, 12.5)
kartu(s, 8.82, 1.55, 3.9, 4.9, "C · Facade teks",
      "SEBELUM\ntangkap_cetak(cafe.laporan)\n\nSESUDAH\nteks_laporan() / teks_operasional()\n\nGUI memanggil versi string; metode print lama tetap ada.",
      HIJAU, 12.5)

# ---------------------------------------------------------------- 7. Perbedaan kode
s = slide_baru("Perbandingan kode", "Perbedaan Kode: Sebelum vs Sesudah", 7,
               "Baca per kolom: baris atas kode lama, baris bawah kode baru. Tekan bahwa perilaku contoh tetap sama.")
kolom_kode = [
    ("A · REGISTRY PERAN", NAVY,
     'if r == "Baker":\n    p = Baker(...)\nelif r == "Kasir":\n    p = Kasir(...)\n# diulang di menu & GUI',
     'DAFTAR_PERAN = {\n  "Waiter": (Waiter, None),\n  "Baker": (Baker, "Pastry"),\n}\nkelas, spes = DAFTAR_PERAN.get(peran, ...)\np = kelas(*args)',
     "kafe.py:97-123 · menu dan GUI lewat buat_dari_form()"),
    ("B · ATURAN EVALUASI", GOLD,
     'if p._poin < 100:\n    p._poin += 25\n    if p._poin > 100: ...\nif p._poin >= 100: ...',
     'aturan = muat_aturan()  # data/aturan.json\nif p._poin < self.aturan.batas:\n    p._poin += self.aturan.kenaikan\nif p._poin >= self.aturan.batas: ...',
     "kafe.py:5-27, :156-180 · bawaan tetap 25/100"),
    ("C · FACADE TEKS", HIJAU,
     'buf = io.StringIO()\nwith redirect_stdout(buf):\n    cafe.laporan()\nteks = buf.getvalue()',
     'teks = cafe.teks_laporan()\ncafe.laporan()  # tetap print\n# GUI: setText(teks)',
     "kafe.py:209-233 · gui_kafe.py:727-729"),
]
for i, (judul, aksen, sebelum, sesudah, sumber) in enumerate(kolom_kode):
    x = 0.62 + i * 4.10
    kotak(s, x, 1.48, 3.9, 0.42, aksen, bentuk=MSO_SHAPE.RECTANGLE)
    teks(s, x + 0.15, 1.55, 3.6, 0.3, judul, 13, F_TUBUH, PUTIH, True)
    teks(s, x + 0.02, 1.98, 3.9, 0.25, "SEBELUM", 10, F_TUBUH, MERAH, True)
    blok_kode(s, x, 2.24, 3.9, 1.55, sebelum, 9)
    teks(s, x + 0.02, 3.90, 3.9, 0.25, "SESUDAH", 10, F_TUBUH, HIJAU, True)
    blok_kode(s, x, 4.16, 3.9, 1.75, sesudah, 8.8)
    teks(s, x + 0.05, 6.05, 3.8, 0.62, sumber, 10.5, F_TUBUH, SLATE, baris=1.12)
teks(s, 0.62, 6.76, 12.1, 0.24,
     "Kode lengkap: kafe.py, gui_kafe.py, dan docs/kode_sebelum/ tersedia di direktori proyek.",
     10, F_TUBUH, NAVY, True)

# ---------------------------------------------------------------- 8. Dasar & dampak
s = slide_baru("Dasar perubahan", "Mengapa Diubah dan Dampaknya", 8,
               "Hubungkan tiap perubahan ke masalah di kode lama, ke acuan yang dipakai, dan ke angka yang terukur.")
tabel(s, 0.62, 1.52, 12.09, 4.55,
      ["Perubahan", "Dasar / alasan", "Dampak yang teramati"],
      [
          ["A · Registry peran",
           "Duplikasi if/elif di buat_pegawai(), menu(), dan GUI [5]. Maksud Factory Method [1]: keputusan kelas konkret dipusatkan.",
           "Konstruktor langsung 8 → 0; cabang pemilihan peran 12 → 6; satu jalur buat_dari_form() untuk CLI dan GUI."],
          ["B · Aturan evaluasi",
           "Literal +25 dan 100 tertanam di StoreManager [5]. Maksud Strategy [1]: aturan dipisahkan dari objek yang diatur.",
           "Bobot dibaca dari data/aturan.json; uji 10/50 menghasilkan poin 50 dan DIPECAT; nilai bawaan tetap 25/100."],
          ["C · Facade teks",
           "GUI memakai tangkap_cetak() untuk menangkap print [5]. Maksud Facade [1]: akses ke sekumpulan operasi disederhanakan.",
           "tangkap_cetak(), io, dan redirect_stdout dihapus; empat pemeriksaan kesetaraan memberi hasil sama."],
          ["Cara menilai hasil",
           "Rancangan before/after [2], AST sebagai bukti struktural [3], dan hasil studi yang saling bertentangan [4].",
           "CI95 bootstrap dan uji tanda dipakai; hasil negatif tetap dilaporkan; akses atribut internal 15 → 15 belum membaik."],
      ], [2.28, 4.75, 5.06], 10.5)
teks(s, 0.62, 6.25, 12.1, 0.55,
     "Dampak waktu tidak signifikan pada beban ini: rasio 1,1641 (CI95 0,6789–1,5510; p = 1,0); selisih memori +0,07 KiB.",
     11.5, F_TUBUH, MERAH, True)

# ---------------------------------------------------------------- 9. Metode
s = slide_baru("Metode eksperimen", "Pengukuran yang Adil dan Dapat Diulang", 9,
               "Sebutkan angka testbed dan jelaskan mengapa baseline 12 peran dibuat ekuivalen.")
kotak(s, 0.62, 1.55, 5.6, 4.9, PUTIH, GARIS)
teks(s, 0.88, 1.75, 5.1, 0.4, "KONFIGURASI", 14, F_TUBUH, NAVY, True)
tabel(s, 0.88, 2.25, 5.1, 3.9,
      ["Item", "Nilai"],
      [
          ["Interpreter", "CPython " + INFO["python"]],
          ["Sistem", "Windows 11"],
          ["Objek/putaran", str(INFO["n_objek"])],
          ["Pengulangan", str(INFO["pengulangan"]) + " pasangan"],
          ["Bootstrap", str(INFO["bootstrap"]) + " resample"],
          ["Memori", str(INFO["pengulangan_memori"]) + " pengukuran"],
          ["Instrumen", "perf_counter, tracemalloc, ast"],
      ], [1.9, 3.2], 11)
kartu(s, 6.45, 1.55, 6.26, 2.30, "Keadilan baseline",
      "Dua belas kelas simulasi identik dipakai kedua skema. Target ditempatkan di awal, tengah, dan akhir rantai.",
      NAVY, 13)
kartu(s, 6.45, 4.02, 6.26, 2.43, "Metrik utama",
      "Median rasio waktu sesudah/sebelum, CI95 bootstrap, uji tanda dua sisi, puncak memori, dan jumlah simpul AST.",
      GOLD, 13)

# ---------------------------------------------------------------- 10. Hasil waktu
s = slide_baru("Hasil A", "Waktu: Keunggulan Tidak Selalu Muncul", 10,
               "Sampaikan hasil negatif dengan jujur: empat peran justru lebih lambat; keunggulan hanya kecenderungan.")
kpi(s, 0.62, 1.50, 3.9, 1.35, f"{R['rasio_4_peran']:.4f}", "Rasio median 4 peran (sesudah/sebelum)", MERAH)
kpi(s, 4.72, 1.50, 3.9, 1.35, "0,6789–1,5510", "CI95 4 peran · p = 1,0", MERAH)
kpi(s, 8.82, 1.50, 3.9, 1.35, "0,9711", "Rasio posisi akhir · awal 1,2707 · tengah 1,0009", NAVY)
gambar(s, BUKTI / "gambar1_waktu4.png", 0.62, 3.05, 6.0, 3.35)
gambar(s, BUKTI / "gambar6_posisi.png", 6.78, 3.05, 5.93, 3.35)
teks(s, 0.62, 6.45, 12.1, 0.35,
     "CI95 posisi akhir 0,6000–1,3963 melintasi 1,0 → dibaca sebagai kecenderungan, bukan perbedaan terbukti.",
     11.5, F_TUBUH, SLATE, miring=True)

# ---------------------------------------------------------------- 11. Hasil lainnya
s = slide_baru("Hasil B", "Memori, Struktur, dan Kesetaraan", 11,
               "Tekan tiga poin: memori tidak berubah material, duplikasi konstruktor hilang, perilaku contoh tetap sama.")
kpi(s, 0.62, 1.50, 3.9, 1.25, "+0,07 KiB", "Selisih median memori puncak", NAVY)
kpi(s, 4.72, 1.50, 3.9, 1.25, "8 → 0", "Konstruktor langsung di menu/GUI", HIJAU)
kpi(s, 8.82, 1.50, 3.9, 1.25, "12 → 6", "Cabang if/elif pemilihan peran", HIJAU)
gambar(s, BUKTI / "gambar4_memori.png", 0.62, 2.95, 6.0, 2.85)
gambar(s, BUKTI / "gambar5_struktur.png", 6.78, 2.95, 5.93, 2.85)
tabel(s, 0.62, 5.95, 12.09, 0.92,
      ["Laporan", "Operasional", "Evaluasi", "JSON"],
      [["sama", "sama", "sama", "sama"]],
      [3.02, 3.02, 3.02, 3.03], 11)

# ---------------------------------------------------------------- 12. Bukti
s = slide_baru("Bukti hasil running", "Yang Bisa Ditunjukkan ke Dosen", 12,
               "Tunjukkan screenshot GUI dan sebutkan file log/manifest; jelaskan bahwa grafik berasal dari JSON hasil run.")
gambar(s, BUKTI / "screenshot_gui_kafe.png", 0.62, 1.55, 7.3, 4.05)
kotak(s, 0.62, 5.72, 7.3, 0.95, PUTIH, GARIS)
teks(s, 0.82, 5.86, 6.9, 0.65,
     "Screenshot jendela PyQt6 saat aplikasi berjalan · data terbaca dari karyawan.json",
     11.5, F_TUBUH, SLATE)
kartu(s, 8.12, 1.55, 4.59, 1.45, "log_benchmark_mentah.txt",
      "Timestamp, perintah, interpreter, hash skrip, seluruh keluaran benchmark.", NAVY, 11.5)
kartu(s, 8.12, 3.15, 4.59, 1.45, "log_konsol_kafe.txt",
      "Eksekusi nyata kafe.py dengan input menu 4 → 2 → 7.", GOLD, 11.5)
kartu(s, 8.12, 4.75, 4.59, 1.45, "MANIFEST_SHA256.txt",
      "Daftar hash artefak dan jalur verifikasi · CARA_VERIFIKASI.md tersedia.", HIJAU, 11.5)

# ---------------------------------------------------------------- 13. Audit
s = slide_baru("Perbaikan mutu", "Audit IEEE Mengubah Hasil", 13,
               "Jelaskan bahwa audit menemukan masalah nyata dan perbaikan dilakukan sebelum paper final.")
tabel(s, 0.62, 1.55, 12.09, 4.75,
      ["Temuan audit", "Severity", "Tindakan yang diterapkan"],
      [
          ["Baseline 12 peran tidak ekuivalen", "Critical", "12 kelas simulasi identik + uji posisi"],
          ["Klaim kausal tanpa uji statistik", "Critical", "Bootstrap CI95 + uji tanda eksak"],
          ["Sumbu memori dipotong di 905 KiB", "Major", "Sumbu penuh 0–1000 KiB"],
          ["Judul 'Implementasi' vs analogi", "Major", "Judul diubah jadi 'Penerapan Analogi'"],
          ["DOI [2] 404", "High", "Diganti ...3098, tahun 2025"],
          ["[6]/[7] tidak dikutip di teks", "Medium", "Disisipkan di Bab III"],
      ], [4.6, 1.5, 5.99], 12)
teks(s, 0.62, 6.45, 12.1, 0.35,
     "Hasil negatif tetap dilaporkan: keunggulan waktu tidak signifikan pada sampel 11 pasangan.",
     11.5, F_TUBUH, MERAH, True)

# ---------------------------------------------------------------- 14. Penutup
s = slide_baru("Penutup", "Kontribusi, Batasan, dan Langkah Berikut", 14,
               "Akhiri dengan ringkasan jujur dan undangkan pertanyaan.")
kartu(s, 0.62, 1.55, 3.9, 3.5, "Kontribusi",
      "Implementasi tiga penyesuaian pola desain sebagai analogi parsial, kode lengkap di project, dan bukti yang dapat diulang.",
      HIJAU, 13)
kartu(s, 4.72, 1.55, 3.9, 3.5, "Batasan",
      "Satu mesin, 11 pasangan, peran ke-5 s/d ke-12 simulasi, GUI tidak di-benchmark, CI masih lebar.",
      MERAH, 13)
kartu(s, 8.82, 1.55, 3.9, 3.5, "Lanjutan",
      "Perbesar sampel, uji peran nyata tambahan, jalankan GUI saat beban, rapikan akses DatabaseJSON dan parse_gaji().",
      NAVY, 13)
kotak(s, 0.62, 5.35, 12.09, 1.35, NAVY, bentuk=MSO_SHAPE.ROUNDED_RECTANGLE)
teks(s, 0.62, 5.62, 12.09, 0.6, "Terima Kasih · Ada Pertanyaan?", 26, F_JUDUL, PUTIH, True, rata=PP_ALIGN.CENTER)
teks(s, 0.62, 6.25, 12.09, 0.3, "Paper revisi4, log eksekusi, grafik, dan screenshot tersedia di folder project.",
     11, F_TUBUH, GOLD, rata=PP_ALIGN.CENTER)

prs.save(OUTPUT)
print("Tersimpan:", OUTPUT)
print("Slide:", len(prs.slides))
