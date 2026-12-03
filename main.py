"""Titik masuk aplikasi LangganIn (jalankan dengan: python main.py)."""
import os                # library os: menyusun path file agar tidak bergantung folder kerja
import tkinter as tk     # library tkinter: GUI bawaan Python (dipakai untuk jendela utama)

from langganin.services import LanggananManager   # class pengelola data (logika bisnis)
from langganin.ui import AplikasiUI               # class antarmuka (tampilan)

# Path data dihitung dari lokasi main.py, jadi aplikasi bisa dijalankan dari folder mana pun
PATH_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "data", "langganan.csv")

if __name__ == "__main__":
    root = tk.Tk()                                  # 1. buat jendela utama
    manager = LanggananManager(PATH_DATA)           # 2. muat data dari CSV (dibuat otomatis bila belum ada)
    AplikasiUI(root, manager)                       # 3. pasang antarmuka di jendela
    root.mainloop()                                 # 4. jalankan aplikasi sampai jendela ditutup
