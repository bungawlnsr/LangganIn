"""Penyimpanan data ke file CSV (selalu memakai with open)."""
import csv
from datetime import date
from .models import KOLOM, buat_langganan


def muat_data(path):
    """Baca CSV menjadi list Langganan.

    File hilang -> dibuat baru ('x') berisi header, mengembalikan list kosong.
    Baris rusak dilewati agar aplikasi tidak crash.
    """
    hasil = []
    try:
        with open(path, "r", newline="", encoding="utf-8") as f:
            for baris in csv.DictReader(f):
                try:
                    hasil.append(buat_langganan(
                        baris["siklus"], baris["id"], baris["nama"],
                        baris["kategori"], baris["harga"],
                        date.fromisoformat(baris["tanggal"]),
                        baris["aktif"] == "True"))
                except (ValueError, TypeError, KeyError):
                    print(f"[Peringatan] Baris rusak dilewati: {baris}")
    except FileNotFoundError:
        with open(path, "x", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(KOLOM)
    return hasil


def simpan_data(path, daftar):
    """Tulis ulang seluruh data ke CSV (mode 'w')."""
    with open(path, "w", newline="", encoding="utf-8") as f:
        penulis = csv.writer(f)
        penulis.writerow(KOLOM)
        for l in daftar:
            penulis.writerow(l.to_row())
