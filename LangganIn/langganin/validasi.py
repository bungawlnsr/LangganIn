"""Validasi input pengguna."""
from datetime import datetime
from .models import KATEGORI

FORMAT_TANGGAL = "%d-%m-%Y"


def parse_tanggal(teks):
    """Ubah teks dd-mm-yyyy menjadi objek date. ValueError jika salah format."""
    try:
        return datetime.strptime(teks, FORMAT_TANGGAL).date()
    except ValueError:
        raise ValueError("Tanggal harus berformat dd-MM-yyyy, contoh: 15-12-2026")


def validasi_langganan(**data):
    """Validasi data langganan memakai **kwargs.

    Raise ValueError jika ada field kosong, kategori/siklus tidak dikenal,
    harga bukan angka, atau harga tidak positif.
    Mengembalikan tuple (harga, tanggal) yang sudah dikonversi.
    """
    for field in ("kategori", "siklus", "nama", "harga", "tanggal"):
        if not str(data.get(field) or "").strip():
            raise ValueError("Seluruh kolom form wajib diisi!")
    if data["kategori"] not in KATEGORI:
        raise ValueError("Kategori tidak dikenal.")
    if data["siklus"] not in ("Bulanan", "Tahunan"):
        raise ValueError("Siklus harus Bulanan atau Tahunan.")
    try:
        harga = float(str(data["harga"]).replace(".", ""))
    except ValueError:
        raise ValueError("Harga harus berupa angka, contoh: 54000")
    if harga <= 0:
        raise ValueError("Harga harus berupa angka positif.")
    return harga, parse_tanggal(str(data["tanggal"]).strip())
