"""Titik masuk aplikasi LangganIn."""
import tkinter as tk
from langganin.services import LanggananManager
from langganin.ui import AplikasiUI

if __name__ == "__main__":
    root = tk.Tk()
    AplikasiUI(root, LanggananManager("data/langganan.csv"))
    root.mainloop()
