# LangganIn - Pencatatan Langganan Digital

Aplikasi desktop (Tkinter) untuk mencatat langganan digital: tambah/ubah/hapus,
cari, urutkan (merge sort), filter kategori, dan ringkasan pengeluaran.

## Menjalankan
- Aplikasi : `python main.py`
- Unit test: `python -m unittest discover -v`

(Jalankan dari folder yang berisi `main.py`. Tkinter sudah bawaan Python.)

## Struktur
- `main.py`              titik masuk aplikasi
- `langganin/models.py`  class Langganan, LanggananBulanan, LanggananTahunan
- `langganin/services.py` class LanggananManager, merge_sort, total_pengeluaran
- `langganin/storage.py` baca/tulis CSV (with open)
- `langganin/validasi.py` validasi input (raise ValueError)
- `langganin/ui.py`      class AplikasiUI (Tkinter)
- `tests/`               unit test (unittest)
- `data/langganan.csv`   data tabular
