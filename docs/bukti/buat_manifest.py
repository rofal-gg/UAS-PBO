"""Buat manifest SHA-256 untuk seluruh artefak bukti di docs/bukti/."""

import datetime
import hashlib
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
BUKTI = BASE / "docs" / "bukti"
OUT = BUKTI / "MANIFEST_SHA256.txt"

POLA = [
    "kafe.py",
    "gui_kafe.py",
    "data/karyawan.json",
    "data/aturan.json",
    "docs/kode_sebelum/kafe.py",
    "docs/kode_sebelum/gui_kafe.py",
    "docs/bukti/bench_kafe.py",
    "docs/bukti/buat_grafik.py",
    "docs/bukti/buat_paper.py",
    "docs/bukti/jalankan_bukti.py",
    "docs/bukti/jalankan_kafe.py",
    "docs/bukti/screenshot_gui.py",
    "docs/bukti/buat_manifest.py",
    "docs/bukti/buat_ppt.py",
    "docs/bukti/hasil_benchmark.json",
    "docs/bukti/hasil_benchmark_sebelum_ulang.json",
    "docs/bukti/log_benchmark_mentah.txt",
    "docs/bukti/log_konsol_kafe.txt",
    "docs/bukti/log_pembuatan_gambar.txt",
    "docs/bukti/log_pembuatan_paper.txt",
    "docs/bukti/log_screenshot_gui.txt",
    "docs/bukti/screenshot_gui_kafe.png",
    "docs/bukti/research_brief.md",
    "docs/bukti/claim_evidence_matrix.md",
    "docs/bukti/reviewer_risk_report.md",
    "docs/bukti/figure_table_audit.md",
    "docs/bukti/citation_audit.md",
    "docs/bukti/submitcheck_summary.md",
    "docs/bukti/CARA_VERIFIKASI.md",
    "Paper_PBO_Implementasi_Design_Pattern_Kafe_revisi4.docx",
    "Presentasi_PBO_Implementasi_Design_Pattern_Kafe.pptx",
]

GAMBAR = sorted(p.name for p in BUKTI.glob("gambar*.png"))
POLA += ["docs/bukti/" + n for n in GAMBAR]


def main():
    baris = [
        "# MANIFEST SHA-256 — Bukti Implementasi Pola Desain Sistem Manajemen Kafe",
        "# Dibuat: " + datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "# Format: <sha256>  <jalur relatif terhadap direktori proyek>",
        "",
    ]
    for rel in sorted(set(POLA)):
        p = BASE / rel
        if p.exists():
            h = hashlib.sha256(p.read_bytes()).hexdigest()
            baris.append(f"{h}  {rel}")
        else:
            baris.append("# TIDAK ADA: " + rel)
    OUT.write_text("\n".join(baris) + "\n", encoding="utf-8")
    print("Manifest tersimpan:", OUT.relative_to(BASE))


if __name__ == "__main__":
    main()
