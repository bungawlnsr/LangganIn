"""Antarmuka grafis (Tkinter): class AplikasiUI."""
import tkinter as tk
from tkinter import ttk, messagebox
from .models import KATEGORI
from .services import LanggananManager, total_pengeluaran
from .validasi import FORMAT_TANGGAL

SEMUA = "Semua kategori"
# Kebalikan KATEGORI: label -> kunci
LABEL_KE_KUNCI = {label: kunci for kunci, label in KATEGORI.items()}


def rupiah(nilai):
    """Format angka menjadi 'Rp 54.000'."""
    return "Rp " + f"{nilai:,.0f}".replace(",", ".")


class AplikasiUI:
    """Jendela utama LangganIn."""

    def __init__(self, root, manager: LanggananManager):
        self.root = root
        self.manager = manager
        self.urut_kolom = None   # kolom yang sedang dipakai mengurutkan
        self.urut_desc = False   # True = menurun
        root.title("LangganIn - Pencatatan Langganan Digital")
        root.geometry("1150x560")
        self._buat_widget()
        self.refresh()

    # ---------- Pembuatan tampilan ----------
    def _buat_widget(self):
        ttk.Label(self.root, text="LangganIn",
                  font=("Arial", 20, "bold")).pack(anchor="w", padx=20, pady=(15, 5))

        # Dashboard
        dash = ttk.Frame(self.root)
        dash.pack(anchor="w", padx=20)
        self.lbl_aktif = ttk.Label(dash)
        self.lbl_tagihan = ttk.Label(dash)
        self.lbl_tahunan = ttk.Label(dash)
        for lbl in (self.lbl_aktif, self.lbl_tagihan, self.lbl_tahunan):
            lbl.pack(side="left", padx=(0, 30))

        isi = ttk.Frame(self.root)
        isi.pack(fill="both", expand=True, padx=20, pady=10)

        # Form di kiri
        form = ttk.Frame(isi)
        form.pack(side="left", anchor="n", padx=(0, 20))
        self.var_kategori = tk.StringVar()
        self.var_nama = tk.StringVar()
        self.var_harga = tk.StringVar()
        self.var_siklus = tk.StringVar()
        self.var_tanggal = tk.StringVar()

        ttk.Label(form, text="Kategori:").grid(row=0, column=0, sticky="w", pady=5)
        ttk.Combobox(form, textvariable=self.var_kategori, state="readonly",
                     values=list(KATEGORI.values())).grid(row=0, column=1)
        ttk.Label(form, text="Nama Layanan:").grid(row=1, column=0, sticky="w", pady=5)
        ttk.Entry(form, textvariable=self.var_nama).grid(row=1, column=1, sticky="ew")
        ttk.Label(form, text="Harga (Rp):").grid(row=2, column=0, sticky="w", pady=5)
        ttk.Entry(form, textvariable=self.var_harga).grid(row=2, column=1, sticky="ew")
        ttk.Label(form, text="Siklus Tagihan:").grid(row=3, column=0, sticky="w", pady=5)
        ttk.Combobox(form, textvariable=self.var_siklus, state="readonly",
                     values=["Bulanan", "Tahunan"]).grid(row=3, column=1)
        ttk.Label(form, text="Jatuh Tempo:").grid(row=4, column=0, sticky="w", pady=5)
        ttk.Entry(form, textvariable=self.var_tanggal).grid(row=4, column=1, sticky="ew")
        ttk.Label(form, text="Format: dd-mm-yyyy, mis. 15-12-2026",
                  foreground="gray").grid(row=5, column=0, columnspan=2, sticky="w")

        baris1 = ttk.Frame(form)
        baris1.grid(row=6, column=0, columnspan=2, pady=(10, 3), sticky="w")
        ttk.Button(baris1, text="Tambah", command=self.aksi_tambah).pack(side="left", padx=2)
        ttk.Button(baris1, text="Ubah", command=self.aksi_ubah).pack(side="left", padx=2)
        ttk.Button(baris1, text="Hapus", command=self.aksi_hapus).pack(side="left", padx=2)
        baris2 = ttk.Frame(form)
        baris2.grid(row=7, column=0, columnspan=2, sticky="w")
        ttk.Button(baris2, text="Aktif / Nonaktif", command=self.aksi_toggle).pack(side="left", padx=2)
        ttk.Button(baris2, text="Reset Form", command=self.reset_form).pack(side="left", padx=2)
        ttk.Button(baris2, text="Ringkasan", command=self.aksi_ringkasan).pack(side="left", padx=2)

        # Pencarian + tabel di kanan
        kanan = ttk.Frame(isi)
        kanan.pack(side="left", fill="both", expand=True)
        cari = ttk.Frame(kanan)
        cari.pack(fill="x", pady=(0, 8))
        self.var_cari = tk.StringVar()
        self.var_filter = tk.StringVar(value=SEMUA)
        self.var_cari.trace_add("write", lambda *a: self.refresh())
        ttk.Label(cari, text="Cari nama layanan:").pack(side="left")
        ttk.Entry(cari, textvariable=self.var_cari).pack(side="left", fill="x", expand=True, padx=8)
        kombo = ttk.Combobox(cari, textvariable=self.var_filter, state="readonly",
                             values=[SEMUA] + list(KATEGORI.values()))
        kombo.pack(side="left")
        kombo.bind("<<ComboboxSelected>>", lambda e: self.refresh())

        self.kolom = [("nama", "Layanan", 100), ("kategori", "Kategori", 170),
                      ("siklus", "Siklus", 75), ("harga", "Harga", 95),
                      ("tanggal", "Jatuh Tempo", 100), ("sisa", "Sisa Hari", 85),
                      ("status", "Status", 70)]
        self.tabel = ttk.Treeview(kanan, columns=[k[0] for k in self.kolom],
                                  show="headings", selectmode="browse")
        for kode, judul, lebar in self.kolom:
            # Klik judul kolom = urutkan berdasarkan kolom tersebut
            self.tabel.heading(kode, text=judul,
                               command=lambda k=kode: self.aksi_urut(k))
            self.tabel.column(kode, width=lebar, anchor="w")
        self.tabel.pack(fill="both", expand=True)
        self.tabel.bind("<<TreeviewSelect>>", self.saat_pilih_baris)

    # ---------- Bantuan ----------
    def _baca_form(self):
        """Ambil isi form sebagai dict (untuk dikirim sebagai **kwargs)."""
        return dict(kategori=LABEL_KE_KUNCI.get(self.var_kategori.get(), ""),
                    siklus=self.var_siklus.get(), nama=self.var_nama.get(),
                    harga=self.var_harga.get(), tanggal=self.var_tanggal.get())

    def _id_terpilih(self):
        """ID baris yang dipilih di tabel, atau None."""
        pilih = self.tabel.selection()
        return int(pilih[0]) if pilih else None

    def refresh(self):
        """Isi ulang tabel sesuai filter, pencarian, dan pengurutan."""
        kunci = LABEL_KE_KUNCI.get(self.var_filter.get(), "")
        daftar = self.manager.filter(kategori=kunci)
        daftar = self.manager.cari(self.var_cari.get().strip(), daftar)
        if self.urut_kolom:
            kolom = "tanggal" if self.urut_kolom == "sisa" else self.urut_kolom
            daftar = self.manager.urutkan(kolom, self.urut_desc, daftar)
        self.tabel.delete(*self.tabel.get_children())
        for l in daftar:
            sisa = f"{l.hitung_sisa_hari()} hari" if l.aktif else "-"
            self.tabel.insert("", "end", iid=str(l.id), values=(
                l.nama, l.get_label_kategori(), l.get_siklus(), rupiah(l.harga),
                l.tanggal.strftime(FORMAT_TANGGAL), sisa,
                "Aktif" if l.aktif else "Nonaktif"))
        aktif, tagihan, tahunan = self.manager.ringkas_dashboard()
        self.lbl_aktif.config(text=f"Langganan aktif: {aktif} dari {len(self.manager.data)}")
        self.lbl_tagihan.config(text=f"Tagihan bulan ini: {rupiah(tagihan)}")
        self.lbl_tahunan.config(text=f"Total langganan tahunan: {rupiah(tahunan)}")

    def reset_form(self):
        """Kosongkan form dan batalkan pilihan baris."""
        self.tabel.selection_remove(self.tabel.selection())
        for var in (self.var_kategori, self.var_nama, self.var_harga,
                    self.var_siklus, self.var_tanggal):
            var.set("")

    def saat_pilih_baris(self, event=None):
        """Klik baris tabel -> isi form."""
        id_l = self._id_terpilih()
        for l in self.manager.data:
            if l.id == id_l:
                self.var_kategori.set(l.get_label_kategori())
                self.var_nama.set(l.nama)
                self.var_harga.set(str(int(l.harga)))
                self.var_siklus.set(l.get_siklus())
                self.var_tanggal.set(l.tanggal.strftime(FORMAT_TANGGAL))

    # ---------- Aksi tombol ----------
    def aksi_urut(self, kolom):
        """Urutkan; klik kolom yang sama lagi membalik arah."""
        self.urut_desc = (not self.urut_desc) if self.urut_kolom == kolom else False
        self.urut_kolom = kolom
        self.refresh()

    def aksi_tambah(self):
        try:
            baru = self.manager.tambah(**self._baca_form())
        except ValueError as e:
            messagebox.showwarning("Peringatan", str(e))
            return
        self.refresh()
        self.reset_form()
        messagebox.showinfo("Berhasil", f'Langganan "{baru.nama}" ditambahkan.')

    def aksi_ubah(self):
        id_l = self._id_terpilih()
        if id_l is None:
            messagebox.showwarning("Peringatan", "Pilih dulu langganan di tabel!")
            return
        try:
            self.manager.ubah(id_l, **self._baca_form())
        except ValueError as e:
            messagebox.showwarning("Peringatan", str(e))
            return
        self.refresh()
        messagebox.showinfo("Berhasil", "Data langganan diperbarui.")

    def aksi_hapus(self):
        id_l = self._id_terpilih()
        if id_l is None:
            messagebox.showwarning("Peringatan", "Pilih dulu langganan di tabel!")
            return
        if messagebox.askyesno("Konfirmasi", "Hapus langganan yang dipilih?"):
            self.manager.hapus(id_l)
            self.refresh()
            self.reset_form()

    def aksi_toggle(self):
        id_l = self._id_terpilih()
        if id_l is None:
            messagebox.showwarning("Peringatan", "Pilih dulu langganan di tabel!")
            return
        self.manager.toggle_aktif(id_l)
        self.refresh()

    def aksi_ringkasan(self):
        """Jendela ringkasan: hanya menampilkan total pengeluaran."""
        jendela = tk.Toplevel(self.root)
        jendela.title("Ringkasan Pengeluaran")
        jendela.geometry("420x170")
        ttk.Label(jendela, text="Ringkasan Pengeluaran",
                  font=("Arial", 16, "bold")).pack(pady=(20, 10))
        total = total_pengeluaran(*self.manager.data)   # *args
        ttk.Label(jendela, text=f"Total Pengeluaran: {rupiah(total)}",
                  font=("Arial", 13, "bold")).pack()
        ttk.Button(jendela, text="Tutup", command=jendela.destroy).pack(pady=15)
