"""Unit test LangganIn (terpisah dari UI): data, pencarian, pengurutan, file, validasi."""
import os            # library os: menyusun path file sementara
import tempfile      # library tempfile: folder sementara agar data asli tidak tersentuh
import unittest      # library unittest: kerangka pengujian bawaan Python
from datetime import date   # library datetime: membandingkan tanggal hasil baca file

from langganin.models import buat_langganan
from langganin.services import LanggananManager, merge_sort, total_pengeluaran
from langganin.validasi import validasi_langganan


class TestLangganIn(unittest.TestCase):
    """Kumpulan pengujian untuk logika data, pencarian, pengurutan, dan file."""

    def setUp(self):
        """Buat file CSV sementara berisi 3 data untuk tiap tes."""
        self.dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.dir.name, "tes.csv")
        self.m = LanggananManager(self.path)
        self.m.tambah(kategori="STREAMING", siklus="Bulanan", nama="Netflix",
                      harga="54000", tanggal="25-12-2026")
        self.m.tambah(kategori="CLOUD", siklus="Tahunan", nama="iCloud",
                      harga="310000", tanggal="15-03-2027")
        self.m.tambah(kategori="GAME", siklus="Bulanan", nama="Game Pass",
                      harga="79000", tanggal="30-12-2026")

    def tearDown(self):
        """Hapus folder sementara setelah tiap tes selesai."""
        self.dir.cleanup()

    def test_cari_tidak_peka_huruf(self):
        """Pencarian tidak membedakan huruf besar/kecil; kata tak ada -> list kosong."""
        self.assertEqual(len(self.m.cari("NETflix")), 1)
        self.assertEqual(self.m.cari("xyz"), [])

    def test_urutkan_harga_naik_dan_turun(self):
        """Pengurutan kolom harga benar untuk arah naik dan turun."""
        naik = [l.harga for l in self.m.urutkan("harga")]
        turun = [l.harga for l in self.m.urutkan("harga", desc=True)]
        self.assertEqual(naik, [54000, 79000, 310000])
        self.assertEqual(turun, [310000, 79000, 54000])

    def test_merge_sort_kasus_kecil(self):
        """Merge sort aman untuk list kosong dan satu elemen."""
        self.assertEqual(merge_sort([], key=lambda x: x), [])
        self.assertEqual(merge_sort([5], key=lambda x: x), [5])

    def test_merge_sort_stabil_dan_menurun(self):
        """Nilai kunci sama tidak tertukar urutannya (stabil), baik naik maupun turun."""
        data = [("a", 2), ("b", 1), ("c", 2), ("d", 1)]
        naik = merge_sort(data, key=lambda x: x[1])
        turun = merge_sort(data, key=lambda x: x[1], desc=True)
        self.assertEqual([x[0] for x in naik], ["b", "d", "a", "c"])
        self.assertEqual([x[0] for x in turun], ["a", "c", "b", "d"])

    def test_urutkan_kolom_tidak_dikenal_assert(self):
        """Kolom di luar KUNCI_URUT memicu AssertionError."""
        with self.assertRaises(AssertionError):
            self.m.urutkan("kolom_ngawur")

    def test_total_pengeluaran_args_hanya_yang_aktif(self):
        """Total (*args) = jumlah harga langganan aktif saja."""
        # 54000 + 310000 + 79000 = 443000
        self.assertEqual(total_pengeluaran(*self.m.data), 443000)
        self.m.toggle_aktif(2)   # nonaktifkan iCloud -> tidak ikut dihitung
        self.assertEqual(total_pengeluaran(*self.m.data), 133000)

    def test_biaya_per_siklus(self):
        """Bulanan hanya mengisi biaya bulanan; Tahunan hanya mengisi biaya tahunan."""
        bulanan = buat_langganan("Bulanan", 1, "A", "GAME", 12000, date(2026, 12, 1))
        tahunan = buat_langganan("Tahunan", 2, "B", "GAME", 120000, date(2026, 12, 1))
        self.assertEqual((bulanan.hitung_biaya_bulanan(), bulanan.hitung_biaya_tahunan()),
                         (12000, 0))
        self.assertEqual((tahunan.hitung_biaya_bulanan(), tahunan.hitung_biaya_tahunan()),
                         (0, 120000))

    def test_validasi_menolak_harga_tidak_positif(self):
        """Harga negatif ditolak dengan ValueError."""
        with self.assertRaises(ValueError):
            validasi_langganan(kategori="GAME", siklus="Bulanan", nama="A",
                               harga="-5", tanggal="01-01-2027")

    def test_validasi_menolak_field_kosong(self):
        """Field wajib yang kosong (nama) ditolak dengan ValueError."""
        with self.assertRaises(ValueError):
            validasi_langganan(kategori="GAME", siklus="Bulanan", nama="",
                               harga="1000", tanggal="01-01-2027")

    def test_data_tersimpan_permanen(self):
        """Manager baru yang membuka file sama membaca kembali semua data."""
        baru = LanggananManager(self.path)
        self.assertEqual(len(baru.data), 3)
        self.assertEqual(baru.data[0].tanggal, date(2026, 12, 25))

    def test_filter_kwargs_dan_hapus(self):
        """Filter kategori (**kwargs) dan hapus berdasarkan ID bekerja."""
        self.assertEqual(len(self.m.filter_data(kategori="GAME")), 1)
        self.m.hapus(1)
        self.assertEqual(len(self.m.data), 2)

    def test_ubah_dan_id_tidak_ada(self):
        """Ubah mengganti siklus; hapus ID yang tidak ada memicu ValueError."""
        self.m.ubah(1, kategori="STREAMING", siklus="Tahunan", nama="Netflix Premium",
                    harga="500000", tanggal="01-01-2027")
        self.assertEqual(self.m.data[0].get_siklus(), "Tahunan")
        with self.assertRaises(ValueError):
            self.m.hapus(999)

    def test_file_rusak_tidak_crash(self):
        """Baris CSV yang rusak dilewati, baris valid tetap terbaca."""
        with open(self.path, "a", encoding="utf-8") as f:
            f.write("9,Bulanan,Rusak,GAME,abc,bukan-tanggal,True\n")
        self.assertEqual(len(LanggananManager(self.path).data), 3)

    def test_file_biner_tidak_crash(self):
        """File berisi data biner (bukan teks) tidak membuat program crash."""
        with open(self.path, "wb") as f:
            f.write(b"\xff\xfe\x00\x80 bukan csv")
        self.assertEqual(LanggananManager(self.path).data, [])

    def test_file_hilang_dibuat_baru(self):
        """File yang belum ada dibuat otomatis (mode 'x') dengan data kosong."""
        path_baru = os.path.join(self.dir.name, "belum_ada.csv")
        self.assertEqual(LanggananManager(path_baru).data, [])
        self.assertTrue(os.path.exists(path_baru))


if __name__ == "__main__":
    unittest.main()
