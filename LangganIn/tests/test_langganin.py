"""Unit test LangganIn (terpisah dari UI)."""
import os
import tempfile
import unittest
from datetime import date

from langganin.services import LanggananManager, merge_sort, total_pengeluaran
from langganin.validasi import validasi_langganan


class TestLangganIn(unittest.TestCase):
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
        self.dir.cleanup()

    def test_cari_tidak_peka_huruf(self):
        self.assertEqual(len(self.m.cari("NETflix")), 1)
        self.assertEqual(self.m.cari("xyz"), [])

    def test_urutkan_harga_naik_dan_turun(self):
        naik = [l.harga for l in self.m.urutkan("harga")]
        turun = [l.harga for l in self.m.urutkan("harga", desc=True)]
        self.assertEqual(naik, [54000, 79000, 310000])
        self.assertEqual(turun, [310000, 79000, 54000])

    def test_merge_sort_kasus_kecil(self):
        self.assertEqual(merge_sort([], key=lambda x: x), [])
        self.assertEqual(merge_sort([5], key=lambda x: x), [5])

    def test_total_pengeluaran_args_hanya_yang_aktif(self):
        self.assertEqual(total_pengeluaran(*self.m.data), 443000)
        self.m.toggle_aktif(2)   # nonaktifkan iCloud
        self.assertEqual(total_pengeluaran(*self.m.data), 133000)

    def test_validasi_menolak_harga_tidak_positif(self):
        with self.assertRaises(ValueError):
            validasi_langganan(kategori="GAME", siklus="Bulanan", nama="A",
                               harga="-5", tanggal="01-01-2027")

    def test_validasi_menolak_field_kosong(self):
        with self.assertRaises(ValueError):
            validasi_langganan(kategori="GAME", siklus="Bulanan", nama="",
                               harga="1000", tanggal="01-01-2027")

    def test_data_tersimpan_permanen(self):
        baru = LanggananManager(self.path)
        self.assertEqual(len(baru.data), 3)
        self.assertEqual(baru.data[0].tanggal, date(2026, 12, 25))

    def test_filter_kwargs_dan_hapus(self):
        self.assertEqual(len(self.m.filter(kategori="GAME")), 1)
        self.m.hapus(1)
        self.assertEqual(len(self.m.data), 2)

    def test_file_rusak_tidak_crash(self):
        with open(self.path, "a", encoding="utf-8") as f:
            f.write("9,Bulanan,Rusak,GAME,abc,bukan-tanggal,True\n")
        self.assertEqual(len(LanggananManager(self.path).data), 3)


if __name__ == "__main__":
    unittest.main()
