"""Jalankan kafe.py dengan input menu tetap dan simpan log konsol mentah.

Data asli tidak diubah: kafe.py dan data/karyawan.json disalin ke direktori
sementara, lalu dijalankan dari sana.
"""

import datetime
import hashlib
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
BUKTI = BASE / "docs" / "bukti"
INPUT = "4\n2\n7\n"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    log = [
        "=== BUKTI EKSEKUSI KONSOL kafe.py ===",
        "Waktu lokal     : " + datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "Perintah        : py -3.14 kafe.py",
        "Input menu      : 4 (Operasional), 2 (Laporan), 7 (Simpan + Keluar)",
        "Interpreter     : " + sys.version.replace("\n", " "),
        "Platform        : " + platform.platform(),
        "SHA256 kafe.py  : " + sha256(BASE / "kafe.py"),
        "Catatan         : dijalankan di direktori sementara; data/karyawan.json asli tidak diubah",
        "SHA256 data awal: " + sha256(BASE / "data" / "karyawan.json"),
        "",
        "--- KELUARAN STDOUT/STDERR ---",
        "",
    ]

    with tempfile.TemporaryDirectory(prefix="bukti_kafe_") as tmp:
        root = Path(tmp)
        shutil.copy2(BASE / "kafe.py", root / "kafe.py")
        (root / "data").mkdir()
        shutil.copy2(BASE / "data" / "karyawan.json", root / "data" / "karyawan.json")
        proses = subprocess.run(
            [sys.executable, "kafe.py"],
            cwd=str(root),
            input=INPUT,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        log.append(proses.stdout.rstrip("\n"))
        log += [
            "",
            "--- AKHIR KELUARAN ---",
            f"Kode keluar     : {proses.returncode}",
            "SHA256 data asli setelah eksekusi: " + sha256(BASE / "data" / "karyawan.json"),
            "Waktu selesai   : " + datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        ]

    path = BUKTI / "log_konsol_kafe.txt"
    path.write_text("\n".join(log) + "\n", encoding="utf-8")
    print("Log tersimpan:", path.relative_to(BASE))
    print("Kode keluar:", proses.returncode)


if __name__ == "__main__":
    main()
