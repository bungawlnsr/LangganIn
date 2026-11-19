"""Logika bisnis: class LanggananManager (cari, urut, filter, total)."""
from datetime import date
from .models import buat_langganan
from .validasi import validasi_langganan
from . import storage


def total_pengeluaran(*daftar):
    """Total harga seluruh langganan AKTIF dari sejumlah data (*args)."""
    return sum(l.harga for l in daftar if l.aktif)


def merge_sort(data, key, desc=False):
    """Merge sort buatan sendiri, O(n log n) dan stabil.

    key  : fungsi (lambda) pengambil nilai pembanding.
    desc : True untuk urutan menurun.
    """
    if len(data) <= 1:
        return list(data)
    tengah = len(data) // 2
    kiri = merge_sort(data[:tengah], key, desc)
    kanan = merge_sort(data[tengah:], key, desc)
    hasil, i, j = [], 0, 0
    while i < len(kiri) and j < len(kanan):
        a, b = key(kiri[i]), key(kanan[j])
        ambil_kiri = a >= b if desc else a <= b
        if ambil_kiri:
            hasil.append(kiri[i]); i += 1
        else:
            hasil.append(kanan[j]); j += 1
    return hasil + kiri[i:] + kanan[j:]


# Kunci pengurutan tiap kolom tabel (lambda)
KUNCI_URUT = {
    "nama": lambda l: l.nama.lower(),
    "kategori": lambda l: l.get_label_kategori(),
    "siklus": lambda l: l.get_siklus(),
    "harga": lambda l: l.harga,
    "tanggal": lambda l: l.tanggal,
    "status": lambda l: l.aktif,
}


class LanggananManager:
    """Mengelola kumpulan Langganan dan menyimpannya ke CSV."""

    def __init__(self, path):
        self.path = path
        self.data = storage.muat_data(path)

    def _simpan(self):
        storage.simpan_data(self.path, self.data)

    def _id_baru(self):
        return max((l.id for l in self.data), default=0) + 1

    def tambah(self, **kwargs):
        """Validasi lalu tambahkan langganan baru, simpan ke file."""
        harga, tanggal = validasi_langganan(**kwargs)
        baru = buat_langganan(kwargs["siklus"], self._id_baru(),
                              kwargs["nama"].strip(), kwargs["kategori"],
                              harga, tanggal)
        self.data.append(baru)
        self._simpan()
        return baru

    def ubah(self, id_langganan, **kwargs):
        """Ubah data langganan (status aktif dipertahankan)."""
        harga, tanggal = validasi_langganan(**kwargs)
        for i, l in enumerate(self.data):
            if l.id == id_langganan:
                self.data[i] = buat_langganan(
                    kwargs["siklus"], l.id, kwargs["nama"].strip(),
                    kwargs["kategori"], harga, tanggal, l.aktif)
                self._simpan()
                return self.data[i]
        raise ValueError(f"ID {id_langganan} tidak ditemukan.")

    def hapus(self, id_langganan):
        """Hapus langganan berdasarkan ID. Raise ValueError bila tidak ada."""
        sebelum = len(self.data)
        self.data = [l for l in self.data if l.id != id_langganan]
        if len(self.data) == sebelum:
            raise ValueError(f"ID {id_langganan} tidak ditemukan.")
        self._simpan()

    def toggle_aktif(self, id_langganan):
        """Balik status aktif/nonaktif."""
        for l in self.data:
            if l.id == id_langganan:
                l.aktif = not l.aktif
                self._simpan()
                return
        raise ValueError(f"ID {id_langganan} tidak ditemukan.")

    def cari(self, kata_kunci, daftar=None):
        """Pencarian linear (substring, tanpa huruf besar/kecil) pada nama layanan."""
        sumber = self.data if daftar is None else daftar
        kata = kata_kunci.lower()
        return [l for l in sumber if kata in l.nama.lower()]

    def filter(self, **kwargs):
        """Filter opsional memakai **kwargs: kategori (kunci kategori)."""
        hasil = self.data
        if kwargs.get("kategori"):
            hasil = [l for l in hasil if l.kategori == kwargs["kategori"]]
        return hasil

    def urutkan(self, kolom, desc=False, daftar=None):
        """Urutkan data berdasarkan kolom memakai merge sort + lambda."""
        assert kolom in KUNCI_URUT, f"Kolom '{kolom}' tidak dikenal."
        sumber = self.data if daftar is None else daftar
        return merge_sort(sumber, key=KUNCI_URUT[kolom], desc=desc)

    def ringkas_dashboard(self):
        """Hitung (jumlah aktif, tagihan bulan ini, total langganan tahunan)."""
        hari_ini = date.today()
        aktif, tagihan, tahunan = 0, 0.0, 0.0
        for l in self.data:
            if l.aktif:
                aktif += 1
                tahunan += l.hitung_biaya_tahunan()
                if (l.tanggal.month, l.tanggal.year) == (hari_ini.month, hari_ini.year):
                    tagihan += l.harga
        return aktif, tagihan, tahunan
