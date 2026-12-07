"""Benchmark komparatif kafe.py sebelum dan sesudah penerapan pola desain.

Versi revisi: menambah uji sensitivitas posisi peran, bootstrap CI, uji tanda,
dan pengukuran memori berulang bergantian.

Menjalankan: py -3.14 docs/bukti/bench_kafe.py
Menghasilkan: docs/bukti/hasil_benchmark.json
"""

import ast
import gc
import importlib.util
import io
import json
import math
import platform
import random
import statistics
import sys
import tempfile
import time
import tracemalloc
from contextlib import redirect_stdout
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
SEBELUM = BASE / "docs" / "kode_sebelum" / "kafe.py"
SESUDAH = BASE / "kafe.py"
GUI_SEBELUM = BASE / "docs" / "kode_sebelum" / "gui_kafe.py"
GUI_SESUDAH = BASE / "gui_kafe.py"
N = 8000
PENGULANGAN = 11
MEMORI_PENGULANGAN = 7
BOOTSTRAP = 2000
BENIH = 20261129
PERAN = ["Waiter", "Kasir", "Baker", "Barista"]
PERAN_LOOP = PERAN + [
    "Cleaning", "Security", "Supervisor", "Chef", "Host",
    "Busser", "Delivery", "Intern",
]


def muat_modul(nama, path):
    spes = importlib.util.spec_from_file_location(nama, path)
    modul = importlib.util.module_from_spec(spes)
    spes.loader.exec_module(modul)
    return modul


def data_contoh(n, daftar_peran):
    """Data dengan peran berputar merata (skenario empat peran asli)."""
    return [
        {
            "peran": daftar_peran[i % len(daftar_peran)],
            "nama": "Pegawai" + str(i),
            "id": "X" + str(i),
            "gaji": 1000000.0 + i,
            "spesialisasi": "Pastry",
            "poin": i % 100,
        }
        for i in range(n)
    ]


def data_peran_tetap(n, peran):
    """Data dengan satu peran tetap, untuk uji sensitivitas posisi."""
    return [
        {
            "peran": peran,
            "nama": "Pegawai" + str(i),
            "id": "X" + str(i),
            "gaji": 1000000.0 + i,
            "spesialisasi": "Pastry",
            "poin": 0,
        }
        for i in range(n)
    ]


def buat_kelas_simulasi(daftar):
    """Dua belas kelas nyata agar kedua skema membangun objek yang sama."""
    kelas = {}
    for nama in daftar:
        def init(self, nama_orang, id_orang, gaji, spes=None):
            self.nama = nama_orang
            self.id_pegawai = id_orang
            self.gaji = gaji
            self.spesialisasi = spes
        kelas[nama] = type("Peran_" + nama, (object,), {"__init__": init})
    return kelas


def ringkas_waktu(nilai):
    return {
        "us_per_objek": [round(x, 4) for x in nilai],
        "rata_rata_us": round(statistics.mean(nilai), 4),
        "median_us": round(statistics.median(nilai), 4),
        "simpangan_us": round(statistics.pstdev(nilai), 4),
        "minimum_us": round(min(nilai), 4),
        "maksimum_us": round(max(nilai), 4),
    }


def bootstrap_ci_median(pasangan, ulangan=BOOTSTRAP, benih=BENIH):
    acak = random.Random(benih)
    n = len(pasangan)
    nilai = []
    for _ in range(ulangan):
        sampel = [pasangan[acak.randrange(n)][1] / pasangan[acak.randrange(n)][0] for _ in range(n)]
        nilai.append(statistics.median(sampel))
    nilai.sort()
    return {
        "ci95_rendah": round(nilai[int(0.025 * ulangan)], 4),
        "ci95_tinggi": round(nilai[int(0.975 * ulangan) - 1], 4),
        "ulangan": ulangan,
        "benih": benih,
    }


def uji_tanda(pasangan):
    """Uji tanda dua sisi eksak pada pasangan waktu (tanpa asumsi distribusi)."""
    positif = sum(1 for a, b in pasangan if b > a)
    negatif = sum(1 for a, b in pasangan if b < a)
    n = positif + negatif
    k = max(positif, negatif)
    if n == 0:
        return {"lebih_lambat": positif, "lebih_cepat": negatif, "p_dua_sisi": 1.0}
    p = min(1.0, 2 * sum(math.comb(n, i) for i in range(k, n + 1)) / (2 ** n))
    return {"lebih_lambat": positif, "lebih_cepat": negatif, "p_dua_sisi": round(p, 4)}


def ukur_waktu_berpasangan(fa, fb, data):
    """Ukur fa dan fb bergantian pada setiap putaran agar drift CPU tertutupi."""
    a, b = [], []
    for _ in range(PENGULANGAN):
        for fungsi, wadah in ((fa, a), (fb, b)):
            gc.collect()
            gc.disable()
            awal = time.perf_counter()
            for d in data:
                fungsi(d)
            akhir = time.perf_counter()
            gc.enable()
            wadah.append((akhir - awal) * 1e6 / len(data))
    pasangan = [[round(x, 4), round(y, 4)] for x, y in zip(a, b)]
    rasio = [y / x for x, y in zip(a, b)]
    hasil = {"sebelum": ringkas_waktu(a), "sesudah": ringkas_waktu(b)}
    hasil["rasio_sesudah_per_sebelum"] = round(statistics.median(rasio), 4)
    hasil["pasangan"] = pasangan
    hasil["ci95_rasio"] = bootstrap_ci_median(pasangan)
    hasil["uji_tanda"] = uji_tanda(pasangan)
    return hasil


def ukur_memori_berpasangan(fa, fb, data):
    a, b = [], []
    for _ in range(MEMORI_PENGULANGAN):
        for fungsi, wadah in ((fa, a), (fb, b)):
            gc.collect()
            tracemalloc.start()
            objek = [fungsi(d) for d in data]
            saat_ini, puncak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            wadah.append(round(puncak / 1024, 2))
            del objek

    def ringkas(xs):
        return {
            "kib_per_pengukuran": xs,
            "median_kib": round(statistics.median(xs), 2),
            "minimum_kib": round(min(xs), 2),
            "maksimum_kib": round(max(xs), 2),
        }

    return {"sebelum": ringkas(a), "sesudah": ringkas(b)}


def rantai_berurutan(d, daftar, kelas):
    """Simulasi rantai if/elif: bandingkan peran satu per satu."""
    peran = d.get("peran", daftar[0])
    for nama in daftar:
        if peran == nama:
            return kelas[nama](d["nama"], d["id"], d["gaji"], d.get("spesialisasi"))
    return kelas[daftar[0]](d["nama"], d["id"], d["gaji"], d.get("spesialisasi"))


def lookup_registry(d, peta):
    """Simulasi registry: satu kali pencarian kamus."""
    peran = d.get("peran")
    kelas, spes = peta.get(peran, next(iter(peta.values())))
    return kelas(d["nama"], d["id"], d["gaji"], d.get("spesialisasi") or spes)


def hitung_if_peran(path):
    """Hitung percabangan if/elif yang memilih peran dari variabel r/peran."""
    pohon = ast.parse(path.read_text(encoding="utf-8"))
    n = 0
    for simpul in ast.walk(pohon):
        if not isinstance(simpul, ast.If):
            continue
        for sub in ast.walk(simpul.test):
            if not isinstance(sub, ast.Compare):
                continue
            nama = [x.id for x in ast.walk(sub) if isinstance(x, ast.Name)]
            teks = [x.value for x in ast.walk(sub) if isinstance(x, ast.Constant) and isinstance(x.value, str)]
            if any(v in ("r", "peran", "role") for v in nama) and teks:
                n += 1
                break
    return n


def hitung_konstruktor_di(path, nama_fungsi):
    pohon = ast.parse(path.read_text(encoding="utf-8"))
    n = 0
    for simpul in ast.walk(pohon):
        if isinstance(simpul, (ast.FunctionDef, ast.AsyncFunctionDef)) and simpul.name == nama_fungsi:
            for sub in ast.walk(simpul):
                if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Name):
                    if sub.func.id in ("Waiter", "Kasir", "Baker", "Barista"):
                        n += 1
    return n


def hitung_akses_internal(path):
    """Akses atribut internal dari luar kelas pemiliknya."""
    pohon = ast.parse(path.read_text(encoding="utf-8"))
    n = 0
    untuk = {"jadwal", "riwayat_pecat", "_poin"}
    for simpul in ast.walk(pohon):
        if not isinstance(simpul, ast.ClassDef):
            continue
        for sub in ast.walk(simpul):
            if not isinstance(sub, ast.Attribute) or sub.attr not in untuk:
                continue
            if isinstance(sub.value, ast.Name) and sub.value.id == "self":
                continue
            n += 1
    return n


def tangkap(fungsi):
    buf = io.StringIO()
    with redirect_stdout(buf):
        fungsi()
    return buf.getvalue()


def cek_kesetaraan(lama, baru):
    hasil = {}
    a = lama.contoh_awal()
    b = baru.contoh_awal()
    hasil["laporan_sama"] = tangkap(a.laporan) == b.teks_laporan()
    hasil["operasional_sama"] = tangkap(a.operasional) == b.teks_operasional()

    ma = lama.StoreManager("Pak Anton")
    mb = baru.StoreManager("Pak Anton")
    pa = lama.Waiter("Andi", "W01", 1000000.0)
    pb = baru.Waiter("Andi", "W01", 1000000.0)
    pesan_a = [ma.evaluasi(pa) for _ in range(4)]
    pesan_b = [mb.evaluasi(pb) for _ in range(4)]
    hasil["evaluasi_sama"] = pesan_a == pesan_b and pa.get_poin() == pb.get_poin()

    with tempfile.TemporaryDirectory() as tmp:
        ja = Path(tmp) / "a.json"
        jb = Path(tmp) / "b.json"
        lama.DatabaseJSON(str(ja)).simpan(a)
        baru.DatabaseJSON(str(jb)).simpan(b)
        hasil["json_sama"] = json.loads(ja.read_text(encoding="utf-8")) == json.loads(jb.read_text(encoding="utf-8"))

    return hasil


def main():
    lama = muat_modul("kafe_sebelum", SEBELUM)
    baru = muat_modul("kafe_sesudah", SESUDAH)

    data4 = data_contoh(N, PERAN)
    kelas12 = buat_kelas_simulasi(PERAN_LOOP)
    peta12 = {nama: (kelas[nama], None) for nama, kelas in ((n, kelas12) for n in PERAN_LOOP)}

    posisi = {"awal": 0, "tengah": len(PERAN_LOOP) // 2, "akhir": len(PERAN_LOOP) - 1}
    sensitivitas = {}
    for label, indeks in posisi.items():
        peran = PERAN_LOOP[indeks]
        data = data_peran_tetap(N, peran)
        sensitivitas[label] = {
            "peran_target": peran,
            "indeks": indeks,
            "ukuran": ukur_waktu_berpasangan(
                lambda d: rantai_berurutan(d, PERAN_LOOP, kelas12),
                lambda d: lookup_registry(d, peta12),
                data,
            ),
        }

    hasil = {
        "info": {
            "python": sys.version.split()[0],
            "sistem": platform.platform(),
            "prosesor": platform.processor() or "tidak dilaporkan",
            "resolusi_perf_counter_s": time.get_clock_info("perf_counter").resolution,
            "n_objek": N,
            "pengulangan": PENGULANGAN,
            "pengulangan_memori": MEMORI_PENGULANGAN,
            "bootstrap": BOOTSTRAP,
            "benih": BENIH,
            "periode_gc": "gc.disable() hanya selama satu putaran pengukuran",
            "determinisme_data": "nama, ID, gaji, dan peran dibangun secara deterministik",
            "perintah": "py -3.14 docs/bukti/bench_kafe.py",
            "peran_default": PERAN,
            "peran_skenario_loop": PERAN_LOOP,
        },
        "waktu_4_peran": ukur_waktu_berpasangan(
            lambda d: lama.buat_pegawai(d), lambda d: baru.buat_pegawai(d), data4
        ),
        "sensitivitas_posisi": sensitivitas,
        "waktu_12_peran": sensitivitas["akhir"]["ukuran"],
        "memori": ukur_memori_berpasangan(
            lambda d: lama.buat_pegawai(d), lambda d: baru.buat_pegawai(d), data4
        ),
        "struktur": {
            "if_pemilihan_peran": {
                "sebelum": hitung_if_peran(SEBELUM) + hitung_if_peran(GUI_SEBELUM),
                "sesudah": hitung_if_peran(SESUDAH) + hitung_if_peran(GUI_SESUDAH),
            },
            "konstruktor_langsung_di_menu_dan_gui": {
                "sebelum": hitung_konstruktor_di(SEBELUM, "menu") + hitung_konstruktor_di(GUI_SEBELUM, "tambah_pegawai"),
                "sesudah": hitung_konstruktor_di(SESUDAH, "menu") + hitung_konstruktor_di(GUI_SESUDAH, "tambah_pegawai"),
            },
            "akses_atribut_internal_lintas_kelas": {
                "sebelum": hitung_akses_internal(SEBELUM),
                "sesudah": hitung_akses_internal(SESUDAH),
            },
        },
    }

    hasil["kesetaraan"] = cek_kesetaraan(lama, baru)
    aturan = baru.AturanEvaluasi(10, 50)
    pegawai = baru.Waiter("Uji", "T01", 1000000.0)
    mgr = baru.StoreManager("Pak Anton", aturan)
    pesan = [mgr.evaluasi(pegawai) for _ in range(5)]
    hasil["bobot_teratur"] = {
        "kenaikan": aturan.kenaikan,
        "batas": aturan.batas,
        "poin_akhir": pegawai.get_poin(),
        "pesan_terakhir": pesan[-1],
    }

    hasil["ringkasan"] = {
        "rasio_4_peran": hasil["waktu_4_peran"]["rasio_sesudah_per_sebelum"],
        "ci95_4_peran": hasil["waktu_4_peran"]["ci95_rasio"],
        "uji_tanda_4_peran": hasil["waktu_4_peran"]["uji_tanda"],
        "rasio_posisi": {
            k: v["ukuran"]["rasio_sesudah_per_sebelum"] for k, v in sensitivitas.items()
        },
        "ci95_posisi_akhir": sensitivitas["akhir"]["ukuran"]["ci95_rasio"],
        "uji_tanda_posisi_akhir": sensitivitas["akhir"]["ukuran"]["uji_tanda"],
        "selisih_median_memori_kib": round(
            hasil["memori"]["sesudah"]["median_kib"] - hasil["memori"]["sebelum"]["median_kib"], 2
        ),
    }

    (BASE / "docs" / "bukti").mkdir(parents=True, exist_ok=True)
    (BASE / "docs" / "bukti" / "hasil_benchmark.json").write_text(
        json.dumps(hasil, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print("=== RINGKASAN ===")
    print(json.dumps(hasil["ringkasan"], indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
