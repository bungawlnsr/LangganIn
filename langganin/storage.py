"""Penyimpanan data ke file CSV (selalu memakai with open)."""
import csv                      # library csv: DictReader untuk membaca, writer untuk menulis
from datetime import date       # library datetime: date.fromisoformat untuk membaca tanggal
from .models import KOLOM, buat_langganan


def muat_data(path):
    """Baca CSV menjadi list Langganan.

    File hilang -> dibuat baru ('x') berisi header, mengembalikan list kosong.
    Baris rusak dilewati; file korup (encoding/CSV salah) tidak membuat crash.
    """
    hasil = []
    try:
        with open(path, "r", newline="", encoding="utf-8") as f:   # mode 'r': baca
            for baris in csv.DictReader(f):
                try:
                    hasil.append(buat_langganan(
                        baris["siklus"], baris["id"], baris["nama"],
                        baris["kategori"], baris["harga"],
                        date.fromisoformat(baris["tanggal"]),
                        baris["aktif"] == "True"))
                except (ValueError, TypeError, KeyError):
                    # Satu baris rusak tidak boleh menggagalkan seluruh pemuatan
                    print(f"[Peringatan] Baris rusak dilewati: {baris}")
    except FileNotFoundError:
        # File belum ada: buat baru dengan header saja (mode 'x' = gagal bila sudah ada)
        with open(path, "x", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(KOLOM)
    except (UnicodeDecodeError, csv.Error, OSError) as e:
        # File korup / tidak bisa dibaca: aplikasi tetap jalan dengan data
        # yang berhasil terbaca sampai titik rusak (tidak crash).
        print(f"[Peringatan] File data rusak/tidak terbaca ({type(e).__name__}): {e}")
    return hasil


def simpan_data(path, daftar):
    """Tulis ulang seluruh data ke CSV (mode 'w' = timpa file lama)."""
    with open(path, "w", newline="", encoding="utf-8") as f:
        penulis = csv.writer(f)
        penulis.writerow(KOLOM)             # baris header
        for l in daftar:
            penulis.writerow(l.to_row())    # satu baris per langganan
