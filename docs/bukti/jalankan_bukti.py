"""Jalankan skrip bukti dan simpan log eksekusi mentah bertimestamp.

Pemakaian:
    py -3.14 docs/bukti/jalankan_bukti.py bench
    py -3.14 docs/bukti/jalankan_bukti.py grafik
    py -3.14 docs/bukti/jalankan_bukti.py paper
"""

import datetime
import hashlib
import platform
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
BUKTI = BASE / "docs" / "bukti"

TARGET = {
    "bench": ("bench_kafe.py", "log_benchmark_mentah.txt"),
    "grafik": ("buat_grafik.py", "log_pembuatan_gambar.txt"),
    "paper": ("buat_paper.py", "log_pembuatan_paper.txt"),
}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    pilihan = sys.argv[1] if len(sys.argv) > 1 else "bench"
    if pilihan not in TARGET:
        raise SystemExit("Pilihan harus: bench | grafik | paper")

    skrip, nama_log = TARGET[pilihan]
    path_skrip = BUKTI / skrip
    path_log = BUKTI / nama_log
    perintah = f'py -3.14 docs/bukti/{skrip}'

    baris = [
        "=== BUKTI EKSEKUSI LANGSUNG ===",
        "Waktu lokal     : " + datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "Perintah        : " + perintah,
        "Interpreter     : " + sys.version.replace("\n", " "),
        "Platform        : " + platform.platform(),
        "Direktori kerja : " + str(BASE),
        "SHA256 skrip    : " + sha256(path_skrip),
    ]
    for p in ("bench_kafe.py", "hasil_benchmark.json", "buat_grafik.py", "buat_paper.py"):
        if (BUKTI / p).exists():
            baris.append(f"SHA256 {p:<20}: " + sha256(BUKTI / p))
    for p in ("kafe.py", "gui_kafe.py", "docs/kode_sebelum/kafe.py", "docs/kode_sebelum/gui_kafe.py"):
        if (BASE / p).exists():
            baris.append(f"SHA256 {p:<32}: " + sha256(BASE / p))
    baris += ["", "--- KELUARAN STDOUT/STDERR ---", ""]

    proses = subprocess.run(
        [sys.executable, str(path_skrip)],
        cwd=str(BASE),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    )

    baris.append(proses.stdout.rstrip("\n"))
    baris += [
        "",
        "--- AKHIR KELUARAN ---",
        f"Kode keluar     : {proses.returncode}",
    ]
    hasil = BUKTI / "hasil_benchmark.json"
    if hasil.exists():
        baris.append("SHA256 hasil akhir : " + sha256(hasil))
    baris.append("Waktu selesai   : " + datetime.datetime.now().astimezone().isoformat(timespec="seconds"))

    path_log.write_text("\n".join(baris) + "\n", encoding="utf-8")
    print(f"Log tersimpan: {path_log.relative_to(BASE)}")
    print(f"Kode keluar: {proses.returncode}")


if __name__ == "__main__":
    main()
