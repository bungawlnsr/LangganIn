"""Logika bisnis: class LanggananManager (cari, urut, filter, total)."""
from datetime import date                      # library datetime: tanggal hari ini untuk ringkasan bulan ini
from .models import KATEGORI, buat_langganan   # daftar kategori & factory pembuat objek
from .validasi import validasi_langganan       # validasi input (raise ValueError)
from . import storage                          # baca/tulis file CSV


def total_pengeluaran(*daftar):
    """Total tagihan seluruh langganan AKTIF dari sejumlah data (*args).

    *daftar menerima sebanyak apa pun objek Langganan. Nilainya adalah jumlah
    nominal tagihan (tagihan bulanan + tagihan tahunan), bukan proyeksi setahun.
    """
    return sum(l.harga for l in daftar if l.aktif)


def merge_sort(data, key, desc=False):
    """Merge sort buatan sendiri, O(n log n) dan stabil.

    key  : fungsi (lambda) pengambil nilai pembanding.
    desc : True untuk urutan menurun.
    """
    if len(data) <= 1:                       # basis rekursi: 0/1 elemen sudah terurut
        return list(data)
    tengah = len(data) // 2
    kiri = merge_sort(data[:tengah], key, desc)    # urutkan separuh kiri
    kanan = merge_sort(data[tengah:], key, desc)   # urutkan separuh kanan
    hasil, i, j = [], 0, 0
    while i < len(kiri) and j < len(kanan):        # gabungkan dua bagian terurut
        a, b = key(kiri[i]), key(kanan[j])
        # Tanda "sama dengan" (<= / >=) memilih elemen kiri saat nilai sama -> urutan stabil
        ambil_kiri = a >= b if desc else a <= b
        if ambil_kiri:
            hasil.append(kiri[i]); i += 1
        else:
            hasil.append(kanan[j]); j += 1
    return hasil + kiri[i:] + kanan[j:]         # sisa salah satu bagian ditempel di belakang


# Kunci pengurutan tiap kolom tabel (lambda): kolom -> fungsi pengambil nilai pembanding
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
        """Simpan path file lalu muat data dari CSV (dibuat otomatis bila belum ada)."""
        self.path = path
        self.data = storage.muat_data(path)

    def _simpan(self):
        """Simpan seluruh data ke file; dipanggil setiap ada perubahan."""
        storage.simpan_data(self.path, self.data)

    def _id_baru(self):
        """ID baru = ID terbesar + 1 (mulai dari 1 jika data kosong)."""
        return max((l.id for l in self.data), default=0) + 1

    def tambah(self, **kwargs):
        """Validasi lalu tambahkan langganan baru, simpan ke file."""
        harga, tanggal = validasi_langganan(**kwargs)   # raise ValueError bila input salah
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
                # Objek diganti baru (siklus bisa berubah -> kelas turunan ikut berubah)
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
        if len(self.data) == sebelum:       # jumlah tidak berkurang -> ID tidak ada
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
        sumber = self.data if daftar is None else daftar   # bisa mencari di hasil filter
        kata = kata_kunci.lower()
        return [l for l in sumber if kata in l.nama.lower()]

    def filter_data(self, **kwargs):
        """Filter opsional memakai **kwargs: kategori (kunci kategori)."""
        hasil = self.data
        if kwargs.get("kategori"):          # tanpa kategori -> kembalikan semua data
            hasil = [l for l in hasil if l.kategori == kwargs["kategori"]]
        return hasil

    def urutkan(self, kolom, desc=False, daftar=None):
        """Urutkan data berdasarkan kolom memakai merge sort + lambda."""
        # assert: validasi batas input, kolom di luar KUNCI_URUT dianggap kesalahan program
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
                tahunan += l.hitung_biaya_tahunan()   # hanya langganan bertagihan tahunan
                # Jatuh tempo di bulan & tahun ini dihitung sebagai tagihan bulan ini
                if (l.tanggal.month, l.tanggal.year) == (hari_ini.month, hari_ini.year):
                    tagihan += l.harga
        return aktif, tagihan, tahunan

    def ringkas_per_kategori(self):
        """Ringkasan per kategori (hanya langganan aktif).

        Mengembalikan list tuple: (label kategori, jumlah langganan,
        pengeluaran per bulan, pengeluaran per tahun).
        """
        hasil = []
        for kunci, label in KATEGORI.items():
            aktif = [l for l in self.data if l.kategori == kunci and l.aktif]
            hasil.append((label, len(aktif),
                          sum(l.hitung_biaya_bulanan() for l in aktif),
                          sum(l.hitung_biaya_tahunan() for l in aktif)))
        return hasil