"""Bangkitkan paper .docx bergaya IEEE dari hasil benchmark yang tersimpan.

Versi revisi: klaim dibatasi oleh CI95 dan uji tanda, ada uji sensitivitas
posisi, gambar memori memakai skala penuh, serta referensi terverifikasi.
"""

import json
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

BASE = Path(__file__).resolve().parents[2]
BUKTI = BASE / "docs" / "bukti"
HASIL = json.loads((BUKTI / "hasil_benchmark.json").read_text(encoding="utf-8"))
OUTPUT = BASE / "Paper_PBO_Implementasi_Design_Pattern_Kafe_revisi3.docx"


def font(run, nama="Times New Roman", ukuran=10, tebal=False, miring=False):
    run.font.name = nama
    run.font.size = Pt(ukuran)
    run.bold = tebal
    run.italic = miring
    run._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), nama)
    return run


def paragraf(teks, ukuran=10, tebal=False, miring=False, rata=WD_ALIGN_PARAGRAPH.JUSTIFY,
             sebelum=0, sesudah=6, indent_kiri=0, first_line=0):
    p = dok.add_paragraph()
    p.alignment = rata
    p.paragraph_format.space_before = Pt(sebelum)
    p.paragraph_format.space_after = Pt(sesudah)
    p.paragraph_format.line_spacing = 1.0
    if indent_kiri:
        p.paragraph_format.left_indent = Inches(indent_kiri)
    if first_line:
        p.paragraph_format.first_line_indent = Inches(first_line)
    font(p.add_run(teks), ukuran=ukuran, tebal=tebal, miring=miring)
    return p


def section_heading(teks):
    return paragraf(teks, tebal=True, rata=WD_ALIGN_PARAGRAPH.LEFT, sebelum=10, sesudah=4)


def sub_heading(teks):
    return paragraf(teks, tebal=True, rata=WD_ALIGN_PARAGRAPH.LEFT, sebelum=6, sesudah=3)


def caption(nomor, teks):
    return paragraf("TABLE " + nomor + "\n" + teks, ukuran=8, tebal=True,
                    rata=WD_ALIGN_PARAGRAPH.CENTER, sebelum=8, sesudah=3)


def isi_tabel(nomor, judul, header, baris):
    caption(nomor, judul)
    t = dok.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.autofit = True
    for i, h in enumerate(header):
        sel = t.rows[0].cells[i]
        sel.text = ""
        p = sel.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        font(p.add_run(str(h)), ukuran=8, tebal=True)
    for row in baris:
        sel_row = t.add_row()
        for i, nilai in enumerate(row):
            sel = sel_row.cells[i]
            sel.text = ""
            p = sel.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            font(p.add_run(str(nilai)), ukuran=8)
    paragraf("", sesudah=2)
    return t


def gambar(nomor, teks, nama_file, lebar=6.1):
    p = dok.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(str(BUKTI / nama_file), width=Inches(lebar))
    paragraf("Fig. " + str(nomor) + ". " + teks, ukuran=8,
             rata=WD_ALIGN_PARAGRAPH.CENTER, sesudah=8)


def referensi(nomor, teks):
    return paragraf("[" + str(nomor) + "] " + teks, ukuran=9, sesudah=3,
                    indent_kiri=0.3, first_line=-0.3)


def tambah_nomor_halaman(section):
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run()
    font(run, ukuran=9)
    awal = OxmlElement("w:fldChar")
    awal.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    akhir = OxmlElement("w:fldChar")
    akhir.set(qn("w:fldCharType"), "end")
    run._r.append(awal)
    run._r.append(instr)
    run._r.append(akhir)


dok = Document()
bag = dok.sections[0]
bag.page_width = Inches(8.5)
bag.page_height = Inches(11)
bag.top_margin = Inches(1)
bag.bottom_margin = Inches(1)
bag.left_margin = Inches(1)
bag.right_margin = Inches(1)
tambah_nomor_halaman(bag)

normal = dok.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(10)
normal._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "Times New Roman")
normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.0

info = HASIL["info"]
ring = HASIL["ringkasan"]
w4 = HASIL["waktu_4_peran"]
pos = HASIL["sensitivitas_posisi"]
w12 = HASIL["waktu_12_peran"]
mem = HASIL["memori"]
struk = HASIL["struktur"]
kes = HASIL["kesetaraan"]
bobot = HASIL["bobot_teratur"]


def r4(x):
    return f"{x:.4f}"


def r2(x):
    return f"{x:.2f}"


# ---------- Judul dan penulis ----------
paragraf(
    "Penerapan Analogi Pola Desain pada Sistem Manajemen Kafe: Komparasi Kode Sebelum dan "
    "Sesudah Disertai Bukti Terukur",
    ukuran=14, tebal=True, rata=WD_ALIGN_PARAGRAPH.CENTER, sebelum=6, sesudah=10,
)
paragraf(
    "Muhammand Ainur Rofal Achsony1), Wisnu Aji Saka Pratama Putra2), "
    "Sakhiy Fakhuddiin Muzaffar3), Abdi Firdaus4)",
    ukuran=10, rata=WD_ALIGN_PARAGRAPH.CENTER, sesudah=3,
)
paragraf(
    "1) NIM 250411100015, 2) NIM 250411100099, 3) NIM 250411100014, 4) NIM 250411100018",
    ukuran=9, rata=WD_ALIGN_PARAGRAPH.CENTER, sesudah=3,
)
paragraf(
    "Program Studi Informatika, Universitas Trunojoyo Madura",
    ukuran=9, rata=WD_ALIGN_PARAGRAPH.CENTER, sesudah=10,
)

# ---------- Abstrak ----------
paragraf(
    "Abstrak—Proyek Sistem Manajemen Kafe Belbel Cafe memiliki sebelas kelas Python dengan "
    "abstraksi, pewarisan, enkapsulasi, dan polimorfisme, tetapi belum menerapkan pola desain "
    "Gang of Four secara formal. Studi pendahulu hanya melakukan tinjauan statis tanpa mengubah "
    "kode. Tulisan ini menyajikan tiga penyesuaian implementasi — pendaftar peran berbasis kamus "
    "sebagai analogi Factory Method, objek AturanEvaluasi sebagai analogi Strategy atas bobot "
    "penilaian, dan metode pengembalian teks sebagai analogi Facade — disertai komparasi kode "
    "sebelum dan sesudah serta bukti yang diukur. Rancangan before/after mengikuti studi kasus "
    "Rochimah dkk. [2], sedangkan metrik struktural berbasis AST terinspirasi dari Hsu dkk. [3]. "
    "Pengukuran memakai time.perf_counter() secara berpasangan [6], tracemalloc [7], dan modul ast "
    f"pada {info['n_objek']} objek dengan {info['pengulangan']} pengulangan. Bootstrap 2000 sampel "
    f"memberikan CI95 rasio {r4(ring['ci95_4_peran']['ci95_rendah'])}–"
    f"{r4(ring['ci95_4_peran']['ci95_tinggi'])} untuk empat peran, dengan uji tanda p="
    f"{ring['uji_tanda_4_peran']['p_dua_sisi']}. Uji sensitivitas posisi menghasilkan rasio "
    f"{r4(ring['rasio_posisi']['awal'])}, {r4(ring['rasio_posisi']['tengah'])}, dan "
    f"{r4(ring['rasio_posisi']['akhir'])} untuk posisi awal, tengah, dan akhir; CI95 posisi akhir "
    f"{r4(ring['ci95_posisi_akhir']['ci95_rendah'])}–{r4(ring['ci95_posisi_akhir']['ci95_tinggi'])} "
    f"masih melintasi 1,0. Selisih median memori teramati {r2(ring['selisih_median_memori_kib'])} KiB, "
    "dan pemanggilan konstruktor langsung di menu serta antarmuka grafis turun dari delapan menjadi "
    "nol. Keluaran laporan, operasional, evaluasi, dan JSON tetap sama pada contoh uji. Kata Kunci—"
    "design pattern, analogi parsial, factory method, strategy, facade, kompleksitas AST."
)

section_heading("I. PENDAHULUAN")
sub_heading("A. Latar Belakang")
paragraf(
    "Sistem Manajemen Kafe Belbel Cafe merupakan aplikasi Python untuk mencatat pegawai dengan empat "
    "peran, mengatur shift, menilai kinerja melalui StoreManager, dan menyimpan data ke berkas JSON. "
    "Kode kafe.py terdiri dari sebelas kelas yang memakai ABC dan @abstractmethod sebagai kontrak, "
    "pewarisan bertingkat, enkapsulasi gaji privat, serta polimorfisme pada aktivitas() dan layani(). "
    "Antarmuka PyQt6 pada gui_kafe.py memanggil logika bisnis tanpa menulis ulang aturan."
)
paragraf(
    "Studi pendahulu pada proyek yang sama melakukan identifikasi pola desain secara analogi dengan "
    "batasan tidak mengubah kode sumber [5]. Kajian itu mencatat duplikasi logika pembuatan objek "
    "pada menu dan antarmuka grafis, aturan penilaian yang ditanam tetap, serta metode laporan yang "
    "mencetak langsung sehingga memerlukan penangkapan keluaran. Tulisan ini melanjutkan temuan "
    "tersebut dengan menerapkan penyesuaian implementasi dan menyertakan bukti yang dapat diuji "
    "ulang, termasuk hasil negatif yang tetap dilaporkan."
)
sub_heading("B. Rumusan Masalah dan Tujuan")
paragraf(
    "Pertanyaan yang diajukan adalah bagaimana tiga penyesuaian implementasi dapat diterapkan pada "
    "kode existing tanpa mengubah perilaku dasar, dan apa yang teramati pada waktu pembuatan objek, "
    "jejak memori, serta struktur kode sebelum dan sesudah penerapan. Tujuannya adalah "
    "mendokumentasikan kode kedua versi di dalam direktori proyek sekaligus menyajikan komparasi "
    "yang disertai interval kepercayaan dan pemeriksaan keadilan baseline."
)
sub_heading("C. Batasan")
paragraf(
    "Pengukuran dilakukan pada satu mesin lokal dengan beban sintetis berupa pembuatan objek dari "
    "kamus data. Peran kelima sampai kedua belas pada uji sensitivitas adalah kelas simulasi, bukan "
    "peran nyata aplikasi. Antarmuka grafis tidak dijalankan dalam benchmark; pemeriksaan dilakukan "
    "dengan kompilasi sintaks. Angka yang dilaporkan dipahami sebagai pengamatan pada konfigurasi "
    "dan beban tertentu, bukan sebagai sifat umum pola desain."
)

section_heading("II. RELATED WORK")
paragraf(
    "Gamma dkk. mengelompokkan pola desain ke dalam tiga kategori, yaitu Creational, Structural, dan "
    "Behavioral [1]. Factory Method memusatkan keputusan kelas konkret, Strategy memisahkan aturan "
    "dari objek yang diatur, dan Facade menyederhanakan akses ke sekumpulan operasi [1]."
)
paragraf(
    "Rochimah, Akbar, dan Langsari melakukan eksperimen pada sistem SIA dan mengevaluasi time "
    "behavior, resource utilization, capacity, serta kompleksitas dengan JMeter dan Java Mission "
    "Control [2]. Abstrak publikasi itu melaporkan hasil yang campuran, antara lain penurunan "
    "kualitas time behavior dan resource utilization disertai perubahan pada capacity dan "
    "kompleksitas. Tulisan ini mengikuti rancangan before/after dan kebiasaan mencatat metrik "
    "kinerja dari studi tersebut, dengan perbedaan bahwa beban di sini berupa pembuatan objek "
    "Python lokal, bukan beban HTTP pada sistem enterprise."
)
paragraf(
    "Hsu, Szu-Tu, dan Tsai mengamati perubahan kualitas selama evolusi perangkat lunak melalui "
    "analisis ketergantungan berbasis Abstract Syntax Tree [3]. Studi ini tidak mereproduksi "
    "metode ketergantungan tersebut; yang dipinjam hanyalah gagasan memakai AST sebagai sumber "
    "bukti struktural. Di sini AST dipakai untuk menghitung cabang pemilihan peran dan pemanggilan "
    "konstruktor langsung, yang merupakan metrik yang lebih sempit."
)
paragraf(
    "Wedyan dan Abufakher meninjau limapuluh studi primer dan mencatat bahwa hasil evaluasi pola "
    "desain sering saling bertentangan karena perbedaan metrik, modul yang diukur, dan faktor "
    "perancu [4]. Pernyataan ini mendorong penyajian hasil dengan bahasa deskriptif, pengungkapan "
    "batas pengukuran, serta penolakan terhadap klaim signifikansi tanpa uji statistik. Studi "
    "pendahulu proyek kafe menjadi pembanding lokal karena hanya melakukan tinjauan tanpa "
    "mengubah kode [5]."
)

section_heading("III. METODE IMPLEMENTASI")
sub_heading("A. Pendaftar Peran sebagai Analogi Factory Method")
paragraf(
    "Fungsi buat_pegawai() pada kode awal memilih kelas konkret melalui rantai if/elif sebanyak empat "
    "cabang, dan rantai serupa ditulis ulang pada menu() serta pada metode tambah_pegawai() di "
    "gui_kafe.py. Penyesuaian yang diterapkan adalah kamus DAFTAR_PERAN yang memetakan nama peran "
    "ke pasangan kelas dan nilai spesialisasi bawaan. Pembuatan objek dari JSON kini memakai satu "
    "pencarian kamus, sedangkan pembuatan dari formulir memakai pembantu buat_dari_form() yang "
    "memanggil jalur yang sama."
)
paragraf(
    "Pendekatan ini mengikuti maksud Factory Method [1] dalam hal pemusatan keputusan kelas konkret, "
    "tetapi tidak membentuk hierarki factory abstrak dengan metode create() yang di-override. "
    "Statusnya dengan demikian dipahami sebagai analogi parsial, sejalan dengan batasan pada "
    "studi pendahulu proyek [5]."
)
sub_heading("B. AturanEvaluasi sebagai Analogi Strategy")
paragraf(
    "Nilai kenaikan poin dan batas pemecatan pada StoreManager awalnya ditulis sebagai literal +25 "
    "dan 100. Keduanya dipindahkan ke objek AturanEvaluasi(kenaikan, batas) yang dibaca dari "
    "data/aturan.json bila berkas tersebut tersedia. Nilai bawaan tetap 25 dan 100 agar perilaku "
    "contoh tidak berubah. Variabel evaluasi dapat diatur tanpa menyunting badan metode."
)
sub_heading("C. Metode Pengembalian Teks sebagai Analogi Facade")
paragraf(
    "Metode laporan() dan operasional() pada kode awal mencetak langsung ke stdout. Antarmuka grafis "
    "mengatasi halnya dengan tangkap_cetak() yang mengalihkan stdout ke penyangga. Penyesuaian yang "
    "diterapkan menambahkan teks_laporan() dan teks_operasional() yang mengembalikan string, "
    "sedangkan metode lama tetap mencetak string tersebut agar kompatibilitas terjaga. Antarmuka "
    "grafis kini memanggil versi teks sehingga fungsi penangkap keluaran dihapus."
)
sub_heading("D. Instrumen Pengukuran dan Keadilan Baseline")
paragraf(
    f"Waktu diukur dengan time.perf_counter() [6] pada {info['n_objek']} objek per putaran selama "
    f"{info['pengulangan']} putaran. Versi sebelum dan sesudah dijalankan bergantian pada setiap "
    "putaran; gc.disable() dipakai hanya selama satu putaran untuk mengurangi jeda pengumpul sampah. "
    "Metrik utama adalah median rasio waktu sesudah terhadap sebelum, disertai CI95 dari 2000 "
    f"resample bootstrap berbenih {info['benih']} dan uji tanda dua sisi eksak. Jejak memori diukur "
    f"dengan tracemalloc [7] sebanyak {info['pengulangan_memori']} kali bergantian untuk kedua versi. "
    "Metrik struktural dihitung dari AST pada kafe.py dan gui_kafe.py."
)
paragraf(
    "Keadilan baseline dijaga dengan dua langkah. Pertama, skenario empat peran memakai fungsi "
    "buat_pegawai() asli dari kedua versi. Kedua, skenario dua belas peran memakai dua belas kelas "
    "simulasi yang identik untuk kedua skema; perbedaannya hanya pada jalur pemilihan, yaitu rantai "
    "perbandingan berurutan atau pencarian kamus. Target ditempatkan secara berurutan di posisi awal, "
    "tengah, dan akhir rantai secara berurutan untuk menguji sensitivitas, bukan hanya satu posisi."
)
isi_tabel(
    "I", "Konfigurasi Lingkungan Pengukuran",
    ["Komponen", "Nilai yang Teramati"],
    [
        ["Sistem operasi", str(info["sistem"])[:60]],
        ["Interpreter", "CPython " + info["python"]],
        ["Prosesor", info["prosesor"]],
        ["Resolusi perf_counter", str(info["resolusi_perf_counter_s"]) + " s"],
        ["Jumlah objek per putaran", str(info["n_objek"])],
        ["Pengulangan waktu", str(info["pengulangan"])],
        ["Pengulangan memori", str(info["pengulangan_memori"])],
        ["Bootstrap", str(info["bootstrap"]) + " resample"],
        ["Periode GC", info["periode_gc"]],
        ["Determinisme data", info["determinisme_data"]],
        ["Perintah", info["perintah"]],
        ["Peran bawaan", ", ".join(info["peran_default"])],
        ["Peran simulasi", str(len(info["peran_skenario_loop"])) + " peran"],
    ],
)

section_heading("IV. HASIL DAN PEMBAHASAN")
isi_tabel(
    "II", "Waktu Pembuatan Objek pada Empat Peran (mikrodetik per Objek)",
    ["Versi", "Rata-rata", "Median", "Simpangan", "Minimum", "Maksimum"],
    [
        ["Sebelum", w4["sebelum"]["rata_rata_us"], w4["sebelum"]["median_us"],
         w4["sebelum"]["simpangan_us"], w4["sebelum"]["minimum_us"], w4["sebelum"]["maksimum_us"]],
        ["Sesudah", w4["sesudah"]["rata_rata_us"], w4["sesudah"]["median_us"],
         w4["sesudah"]["simpangan_us"], w4["sesudah"]["minimum_us"], w4["sesudah"]["maksimum_us"]],
    ],
)
paragraf(
    f"Pada empat peran, median rasio sesudah terhadap sebelum teramati sebesar "
    f"{r4(ring['rasio_4_peran'])} dengan CI95 "
    f"{r4(ring['ci95_4_peran']['ci95_rendah'])}–{r4(ring['ci95_4_peran']['ci95_tinggi'])}. "
    f"Uji tanda menunjukkan {ring['uji_tanda_4_peran']['lebih_lambat']} pasangan lebih lambat dan "
    f"{ring['uji_tanda_4_peran']['lebih_cepat']} pasangan lebih cepat, dengan p="
    f"{ring['uji_tanda_4_peran']['p_dua_sisi']}. Dengan demikian, arah pelambatan terlihat pada "
    "pengamatan ini, tetapi bukti statistiknya belum kuat. Hal ini dapat dikaitkan dengan tambahan "
    "pencarian kamus dan pemeriksaan keanggotaan yang tidak ada pada rantai pendek versi awal."
)
gambar(1, "Distribusi waktu empat peran: kotak menandakan Q1–Q3, garis tengah median, whisker rentang penuh; n=11 pasangan.",
       "gambar1_waktu4.png")

isi_tabel(
    "III", "Sensitivitas terhadap Posisi Peran dalam Rantai Dua Belas Peran",
    ["Posisi", "Rata-rata S", "Rata-rata SS", "Rasio Median", "CI95", "p uji tanda"],
    [
        [k, pos[k]["ukuran"]["sebelum"]["rata_rata_us"], pos[k]["ukuran"]["sesudah"]["rata_rata_us"],
         r4(ring["rasio_posisi"][k]),
         (f"{r4(pos[k]['ukuran']['ci95_rasio']['ci95_rendah'])}–"
          f"{r4(pos[k]['ukuran']['ci95_rasio']['ci95_tinggi'])}") if k == "akhir" else "lihat data mentah",
         pos[k]["ukuran"]["uji_tanda"]["p_dua_sisi"]]
        for k in ("awal", "tengah", "akhir")
    ],
)
paragraf(
    "Rasio median untuk posisi awal, tengah, dan akhir berturut-turut teramati sebesar "
    f"{r4(ring['rasio_posisi']['awal'])}, {r4(ring['rasio_posisi']['tengah'])}, dan "
    f"{r4(ring['rasio_posisi']['akhir'])}. Pola ini searah dengan perbedaan kompleksitas antara "
    "perbandingan berurutan dan pencarian kamus. Namun, CI95 posisi akhir "
    f"{r4(ring['ci95_posisi_akhir']['ci95_rendah'])}–{r4(ring['ci95_posisi_akhir']['ci95_tinggi'])} "
    f"masih melintasi 1,0 dan p uji tanda sebesar "
    f"{ring['uji_tanda_posisi_akhir']['p_dua_sisi']}. Keunggulan waktu pada skenario ini dengan "
    "demikian dibaca sebagai kecenderungan, bukan sebagai perbedaan yang terbukti."
)
gambar(2, "Distribusi waktu dua belas peran untuk posisi akhir; kedua skema membangun kelas simulasi yang sama.",
       "gambar2_waktu12.png")
gambar(3, "Rasio median waktu dengan batang dari nol; garis 1,0 menandai titik sama cepat.",
       "gambar3_rasio.png")

isi_tabel(
    "IV", "Jejak Memori Puncak saat Membangun Objek (KiB)",
    ["Versi", "Median", "Minimum", "Maksimum"],
    [
        ["Sebelum", mem["sebelum"]["median_kib"], mem["sebelum"]["minimum_kib"], mem["sebelum"]["maksimum_kib"]],
        ["Sesudah", mem["sesudah"]["median_kib"], mem["sesudah"]["minimum_kib"], mem["sesudah"]["maksimum_kib"]],
    ],
)
paragraf(
    f"Selisih median memori puncak sebesar {r2(ring['selisih_median_memori_kib'])} KiB, dengan "
    f"kisaran {mem['sebelum']['minimum_kib']}–{mem['sebelum']['maksimum_kib']} KiB pada versi sebelum "
    f"dan {mem['sesudah']['minimum_kib']}–{mem['sesudah']['maksimum_kib']} KiB pada versi sesudah. "
    "Pada beban ini tidak terlihat perbedaan yang material. Perubahan struktural yang dilakukan "
    "memang mengubah jalur pemilihan kelas, bukan jumlah objek yang dibuat."
)
gambar(4, "Jejak memori puncak dengan sumbu penuh dari nol; angka di atas batang adalah median tujuh pengukuran.",
       "gambar4_memori.png")

isi_tabel(
    "V", "Metrik Struktural Berbasis AST",
    ["Metrik", "Sebelum", "Sesudah", "Keterangan"],
    [
        ["Cabang if/elif pemilihan peran", struk["if_pemilihan_peran"]["sebelum"],
         struk["if_pemilihan_peran"]["sesudah"], "Sisa cabang terkait spesialisasi formulir"],
        ["Pemanggilan konstruktor di menu/GUI", struk["konstruktor_langsung_di_menu_dan_gui"]["sebelum"],
         struk["konstruktor_langsung_di_menu_dan_gui"]["sesudah"], "Kini melalui buat_dari_form()"],
        ["Akses atribut internal lintas kelas", struk["akses_atribut_internal_lintas_kelas"]["sebelum"],
         struk["akses_atribut_internal_lintas_kelas"]["sesudah"], "Belum berubah pada kedua versi"],
    ],
)
paragraf(
    "Pemanggilan konstruktor langsung di menu dan antarmuka grafis turun dari delapan menjadi nol, "
    "sehingga pembuatan objek terpusat pada satu pembantu. Jumlah cabang if/elif terkait peran turun "
    "dari dua belas menjadi enam; enam cabang yang tersisa berada pada logika spesialisasi formulir. "
    "Akses terhadap atribut internal masih berjumlah sama, sehingga bagian ini belum menjadi "
    "penyesuaian yang dilakukan."
)
gambar(5, "Jumlah cabang pemilihan peran dan pemanggilan konstruktor langsung pada kedua versi.",
       "gambar5_struktur.png")
gambar(6, "Sensitivitas rasio terhadap posisi target; CI95 posisi akhir melintasi 1,0.",
       "gambar6_posisi.png")

isi_tabel(
    "VI", "Pemeriksaan Kesetaraan Perilaku dan Pengujian Bobot",
    ["Pemeriksaan", "Hasil"],
    [
        ["Keluaran laporan() sama dengan teks_laporan()", "Ya" if kes["laporan_sama"] else "Tidak"],
        ["Keluaran operasional() sama dengan teks_operasional()", "Ya" if kes["operasional_sama"] else "Tidak"],
        ["Pesan dan poin evaluasi identik", "Ya" if kes["evaluasi_sama"] else "Tidak"],
        ["JSON hasil simpan identik", "Ya" if kes["json_sama"] else "Tidak"],
        ["Bobot yang diuji", f"kenaikan={bobot['kenaikan']}, batas={bobot['batas']}"],
        ["Poin akhir dan pesan", f"{bobot['poin_akhir']} — {bobot['pesan_terakhir']}"],
    ],
)
paragraf(
    "Empat pemeriksaan kesetaraan menunjukkan hasil yang sama antara kedua versi pada contoh uji; "
    "datanya dapat diperiksa pada docs/bukti/hasil_benchmark.json. Pengujian terpisah dengan "
    "kenaikan 10 dan batas 50 menghasilkan poin 50 serta pesan pemecatan, yang menunjukkan bahwa "
    "variabel evaluasi dapat diatur tanpa menyunting metode."
)
sub_heading("Keterbatasan")
paragraf(
    "Beberapa hal masih terbuka. Pengukuran memakai satu mesin dan beban sintetis, sehingga angka "
    "dapat berubah pada konfigurasi lain. Sampel berpasangan berjumlah sebelas, sehingga CI95 "
    "cukup lebar. Peran kelima sampai kedua belas adalah simulasi. Metrik AST menghitung bentuk "
    "sintaks, bukan perilaku runtime. DatabaseJSON masih mengakses struktur internal SistemCafe "
    "secara langsung, dan pembantu parse_gaji() masih ditulis ulang di gui_kafe.py."
)

section_heading("V. KESIMPULAN")
paragraf(
    "Tiga penyesuaian implementasi telah diterapkan pada Sistem Manajemen Kafe, yaitu pendaftar "
    "peran berbasis kamus, objek aturan evaluasi yang dapat diatur, dan metode pengembalian teks "
    "untuk laporan serta operasional. Kode kedua versi tersimpan di dalam direktori proyek pada "
    "jalur yang tercantum pada Lampiran A dan tidak disalin ke dalam paper."
)
paragraf(
    "Pada empat peran, waktu versi sesudah cenderung lebih lambat dengan p uji tanda 0,2266. Pada "
    "dua belas peran simulasi, rasio lebih rendah hanya teramati ketika target berada di akhir "
    "rantai, dengan CI95 yang masih melintasi 1,0. Jejak memori tidak menunjukkan perbedaan yang "
    "material. Struktur kode menunjukkan berkurangnya pemanggilan konstruktor langsung dari delapan "
    "menjadi nol, sementara keluaran laporan, operasional, evaluasi, dan JSON tetap sama pada "
    "contoh uji."
)
paragraf(
    "Penyesuaian ini dipahami sebagai penerapan analogi pola desain, bukan klaim implementasi formal "
    "Gang of Four maupun klaim keunggulan yang berlaku umum. Pengembangan lanjutan dapat "
    "memperbesar sampel, menguji peran nyata tambahan, menjalankan antarmuka grafis secara runtime, "
    "serta merapikan akses DatabaseJSON dan duplikasi parse_gaji()."
)

section_heading("ACKNOWLEDGMENTS")
paragraf(
    "Penulis mengucapkan terima kasih kepada dosen pengampu mata kuliah Pemrograman Berorientasi "
    "Objek atas template penulisan dan arahan yang diberikan, serta kepada rekan kelompok atas "
    "diskusi dan pemeriksaan bersama terhadap kode proyek."
)

section_heading("REFERENCES")
referensi(1, "E. Gamma, R. Helm, R. Johnson, and J. Vlissides, Design Patterns: Elements of Reusable Object-Oriented Software. Boston, MA, USA: Addison-Wesley, 1994.")
referensi(2, "S. Rochimah, R. J. Akbar, and K. Langsari, “Investigating design patterns impact on application performance and complexity,” IPTEK J. Technol. Sci., vol. 35, no. 1, pp. 1–17, 2025, doi: 10.12962/j20882033.v35i1.3098.")
referensi(3, "K.-H. Hsu, H.-C. Szu-Tu, and C.-H. Tsai, “Assessing system quality changes during software evolution: The impact of design patterns explored via dependency analysis,” Electronics, vol. 13, no. 8, art. 1444, 2024, doi: 10.3390/electronics13081444.")
referensi(4, "F. Wedyan and S. Abufakher, “Impact of design patterns on software quality: A systematic literature review,” IET Softw., vol. 14, no. 1, pp. 1–17, Feb. 2020, doi: 10.1049/iet-sen.2018.5446.")
referensi(5, "Tim Proyek Sistem Manajemen Kafe, “Paper PBO: Identifikasi dan Komparasi Pola Desain pada Sistem Manajemen Kafe,” laporan proyek internal, Program Studi Informatika, Universitas Trunojoyo Madura, 2026. [Online]. Available: ../project uas/panduan_panduan_template_paper_pbo_studi_kasus_proyek_lama.md")
referensi(6, "Python Software Foundation, “time — Time access and conversions,” Python documentation, 29 Nov. 2026. [Online]. Available: https://docs.python.org/3/library/time.html. [Accessed: 29 Nov. 2026]")
referensi(7, "Python Software Foundation, “tracemalloc — Trace memory allocations,” Python documentation, 29 Nov. 2026. [Online]. Available: https://docs.python.org/3/library/tracemalloc.html. [Accessed: 29 Nov. 2026]")

section_heading("APPENDIX A. LOKASI BERKAS DALAM PROYEK")
paragraf(
    "Kode sumber tidak disalin ke dalam paper. Berikut adalah jalur berkas di dalam direktori "
    "proyek yang dapat dibuka untuk memeriksa kode kedua versi, data pengukuran, dan skrip "
    "pembuat gambar."
)
isi_tabel(
    "VII", "Daftar Berkas Proyek yang Menjadi Sumber Komparasi",
    ["Jalur berkas", "Isi"],
    [
        ["kafe.py", "Kode logika bisnis setelah penyesuaian"],
        ["gui_kafe.py", "Antarmuka PyQt6 setelah penyesuaian"],
        ["docs/kode_sebelum/kafe.py", "Salinan kode logika bisnis sebelum penyesuaian"],
        ["docs/kode_sebelum/gui_kafe.py", "Salinan antarmuka sebelum penyesuaian"],
        ["data/aturan.json", "Nilai kenaikan dan batas evaluasi yang dapat diatur"],
        ["docs/bukti/bench_kafe.py", "Skrip benchmark berpasangan, bootstrap, dan uji tanda"],
        ["docs/bukti/buat_grafik.py", "Skrip pembuat Gambar 1–6 dari data mentah"],
        ["docs/bukti/hasil_benchmark.json", "Data mentah seluruh angka pada Tabel I–VI dan Gambar 1–6"],
        ["docs/bukti/*.md", "Laporan audit SubmitCheck (reviewer, experiment, figure/table, citation, research brief)"],
        ["docs/bukti/log_benchmark_mentah.txt", "Log konsol eksekusi benchmark bertimestamp beserta hash skrip"],
        ["docs/bukti/log_konsol_kafe.txt", "Log konsol eksekusi kafe.py dengan input menu 4-2-7"],
        ["docs/bukti/log_screenshot_gui.txt", "Log eksekusi gui_kafe.py dan hasil tangkapan layar"],
        ["docs/bukti/screenshot_gui_kafe.png", "Tangkapan layar jendela PyQt6 saat aplikasi berjalan"],
        ["docs/bukti/jalankan_bukti.py", "Pembungkus eksekusi yang menulis log mentah"],
        ["docs/bukti/jalankan_kafe.py", "Skrip eksekusi kafe.py di direktori sementara"],
        ["docs/bukti/screenshot_gui.py", "Skrip eksekusi GUI dan tangkapan layar"],
        ["docs/bukti/MANIFEST_SHA256.txt", "Hash SHA-256 seluruh artefak bukti"],
        ["docs/bukti/CARA_VERIFIKASI.md", "Prosedur pengulangan dan pemeriksaan bukti"],
    ],
)
paragraf(
    "Bukti eksekusi disimpan terpisah dari naskah: log konsol benchmark dan log konsol kafe.py "
    "dihasilkan oleh eksekusi langsung, screenshot diambil dari jendela aplikasi yang berjalan, "
    "dan MANIFEST_SHA256.txt memungkinkan pemeriksaan integritas artefak. Angka pada Tabel I–VI dan "
    "Gambar 1–6 kini berasal dari hasil benchmark yang lognya disimpan pada log_benchmark_mentah.txt."
)

dok.save(OUTPUT)
print("Tersimpan:", OUTPUT)
print("Paragraf:", len(dok.paragraphs), "Tabel:", len(dok.tables))
