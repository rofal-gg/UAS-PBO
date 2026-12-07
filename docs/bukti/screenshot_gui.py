"""Jalankan gui_kafe.py dan tangkap layar sebagai bukti runtime nyata.

Jika sesi Windows tidak mengizinkan tangkapan layar, kegagalan dicatat jujur
ke log dan tidak ada gambar palsu yang dibuat.
"""

import ctypes
import datetime
import hashlib
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image, ImageGrab, ImageStat

BASE = Path(__file__).resolve().parents[2]
BUKTI = BASE / "docs" / "bukti"
PY39 = Path(r"C:\Users\achsony\Documents\Pemrograman Dekstop\venv39\Scripts\pythonw.exe")
OUT = BUKTI / "screenshot_gui_kafe.png"
LOG = BUKTI / "log_screenshot_gui.txt"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bawa_ke_depan(judul_kunci="BELBEL CAFE"):
    try:
        user32 = ctypes.windll.user32
        ditemukan = []

        @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
        def kunjungi(hwnd, _):
            if user32.IsWindowVisible(hwnd):
                panjang = user32.GetWindowTextLengthW(hwnd)
                if panjang:
                    buf = ctypes.create_unicode_buffer(panjang + 1)
                    user32.GetWindowTextW(hwnd, buf, panjang + 1)
                    if judul_kunci.lower() in buf.value.lower():
                        ditemukan.append(hwnd)
                        return False
            return True

        user32.EnumWindows(kunjungi, 0)
        if ditemukan:
            hwnd = ditemukan[0]
            user32.ShowWindow(hwnd, 9)
            user32.SetForegroundWindow(hwnd)
            return hwnd
    except Exception as eks:
        return "gagal: " + str(eks)
    return None


def main():
    baris = [
        "=== BUKTI RUNTIME GUI ===",
        "Waktu lokal      : " + datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "Perintah         : " + str(PY39) + " gui_kafe.py",
        "SHA256 gui_kafe  : " + sha256(BASE / "gui_kafe.py"),
        "SHA256 kafe.py   : " + sha256(BASE / "kafe.py"),
    ]

    if not PY39.exists():
        baris += ["Hasil           : GAGAL — interpreter PyQt6 tidak ditemukan", ""]
        LOG.write_text("\n".join(baris), encoding="utf-8")
        print("GAGAL: interpreter tidak ada")
        return

    proses = subprocess.Popen(
        [str(PY39), "gui_kafe.py"],
        cwd=str(BASE),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    try:
        time.sleep(5)
        baris.append("PID GUI          : " + str(proses.pid))
        if proses.poll() is not None:
            baris.append("Hasil           : GAGAL — proses GUI sudah keluar sebelum tangkapan")
        else:
            hwnd = bawa_ke_depan()
            baris.append("Jendela depan    : " + str(hwnd))
            time.sleep(2)
            try:
                gambar = ImageGrab.grab()
                abu = gambar.convert("L")
                stat = ImageStat.Stat(abu)
                minimum, maksimum = abu.getextrema()
                baris.append("Ukuran gambar    : " + str(gambar.size))
                baris.append("Simpangan abu-abu: " + str(round(stat.stddev[0], 2)))
                baris.append("Rentang abu-abu  : " + str((minimum, maksimum)))
                gambar.save(OUT)
                baris.append("Hasil           : BERHASIL — " + OUT.name)
                if stat.stddev[0] < 1.0:
                    baris.append("Peringatan      : gambar nyaris polos; periksa apakah sesi desktop aktif")
            except Exception as eks:
                baris.append("Hasil           : GAGAL — " + repr(eks))
    finally:
        if proses.poll() is None:
            proses.terminate()
            try:
                keluar, _ = proses.communicate(timeout=5)
            except subprocess.TimeoutExpired:
                proses.kill()
                keluar, _ = proses.communicate()
        else:
            keluar, _ = proses.communicate()
        baris.append("Kode keluar GUI  : " + str(proses.returncode))
        if keluar and keluar.strip():
            baris += ["", "--- KELUARAN GUI ---", keluar.rstrip("\n")]
        baris.append("Waktu selesai    : " + datetime.datetime.now().astimezone().isoformat(timespec="seconds"))
        LOG.write_text("\n".join(baris) + "\n", encoding="utf-8")

    print("Log tersimpan:", LOG.relative_to(BASE))
    print(baris[-3] if len(baris) >= 3 else "")


if __name__ == "__main__":
    main()
