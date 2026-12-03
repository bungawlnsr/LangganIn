"""Antarmuka grafis (Tkinter): class AplikasiUI dengan tema warna ungu.

Jendela punya menu samping dengan dua halaman:
  1. Dashboard : form, pencarian, filter, dan tabel data.
  2. Ringkasan : tabel pengeluaran per kategori dan total keseluruhan.
"""
import tkinter as tk                        # library tkinter: widget GUI dasar (Frame, Label, Button)
from tkinter import ttk, messagebox         # ttk: widget bertema (Treeview, Combobox); messagebox: dialog pesan
from .models import KATEGORI                # daftar kategori untuk dropdown
from .services import LanggananManager, total_pengeluaran   # logika bisnis (tanpa logika di UI)
from .validasi import FORMAT_TANGGAL        # format tanggal dd-mm-yyyy

SEMUA = "Semua kategori"
# Kebalikan KATEGORI: label -> kunci
LABEL_KE_KUNCI = {label: kunci for kunci, label in KATEGORI.items()}

# ---------- Palet warna tema ----------
SIDEBAR = "#2B1F57"       # latar menu samping
MENU_AKTIF = "#7C5CE0"    # menu yang sedang dibuka
UNGU = "#6B4FBB"          # warna utama (banner, header tabel, tombol utama)
UNGU_TUA = "#55399E"      # warna saat tombol ditekan
UNGU_MUDA = "#E9E3FA"     # latar tombol sekunder
LATAR = "#F4F0FC"         # latar jendela
PUTIH = "#FFFFFF"
TEKS = "#2D2540"
KARTU_1 = "#E4DDF8"       # kartu: langganan aktif / kotak total
KARTU_2 = "#FBE3EC"       # kartu: tagihan bulan ini
KARTU_3 = "#DCEBFA"       # kartu: total langganan tahunan
MERAH_MUDA = "#FBDDE3"    # latar tombol Hapus
MERAH_TEKS = "#B3261E"
BARIS_BELANG = "#F7F4FD"  # warna selang-seling baris tabel

# Pilihan kolom pengurutan: label di tampilan -> kode kolom
KOLOM_URUT = {"Layanan": "nama", "Kategori": "kategori", "Siklus": "siklus",
              "Harga": "harga", "Jatuh Tempo": "tanggal", "Sisa Hari": "sisa",
              "Status": "status"}
KODE_KE_LABEL_URUT = {kode: label for label, kode in KOLOM_URUT.items()}

# Judul dan subjudul banner untuk tiap halaman
JUDUL_HALAMAN = {
    "dashboard": ("Dashboard", "Pencatatan langganan digital"),
    "ringkasan": ("Ringkasan Pengeluaran",
                  "Pengeluaran dari seluruh langganan yang aktif"),
}


def rupiah(nilai):
    """Format angka menjadi 'Rp 54.000' (pemisah ribuan titik)."""
    return "Rp " + f"{nilai:,.0f}".replace(",", ".")


class AplikasiUI:
    """Jendela utama LangganIn (menu samping, halaman Dashboard dan Ringkasan)."""

    def __init__(self, root, manager: LanggananManager):
        """Simpan jendela & manager data, lalu bangun seluruh tampilan."""
        self.root = root
        self.manager = manager
        self.urut_kolom = None   # kolom yang sedang dipakai mengurutkan
        self.urut_desc = False   # True = menurun
        # Urutan inisialisasi: gaya -> widget -> isi tabel -> halaman awal
        root.title("LangganIn - Pencatatan Langganan Digital")
        root.geometry("1280x650")
        root.minsize(1100, 580)
        root.configure(bg=LATAR)
        self._atur_gaya()
        self._buat_widget()
        self.refresh()
        self.tampilkan_halaman("dashboard")

    # ---------- Pengaturan tema ----------
    def _atur_gaya(self):
        """Atur warna widget ttk (tema 'clam' agar warna bisa diubah)."""
        gaya = ttk.Style()
        gaya.theme_use("clam")
        gaya.configure("Treeview", background=PUTIH, fieldbackground=PUTIH,
                       foreground=TEKS, rowheight=28, font=("Arial", 10))
        gaya.configure("Treeview.Heading", background=UNGU, foreground=PUTIH,
                       font=("Arial", 10, "bold"), relief="flat", padding=6)
        gaya.map("Treeview.Heading", background=[("active", UNGU_TUA)])
        gaya.map("Treeview", background=[("selected", "#CBBDF2")],
                 foreground=[("selected", TEKS)])
        gaya.configure("TEntry", padding=4)
        gaya.configure("TCombobox", padding=4)

    def _tombol(self, induk, teks, perintah, warna, warna_teks=PUTIH):
        """Buat tombol datar berwarna."""
        return tk.Button(induk, text=teks, command=perintah, bg=warna,
                         fg=warna_teks, activebackground=UNGU_TUA,
                         activeforeground=PUTIH, relief="flat", bd=0,
                         padx=12, pady=7, cursor="hand2",
                         font=("Arial", 9, "bold"))

    # ---------- Pembuatan tampilan ----------
    def _buat_widget(self):
        """Susun menu samping, banner, lalu kedua halaman."""
        # Menu samping
        samping = tk.Frame(self.root, bg=SIDEBAR, width=210)
        samping.pack(side="left", fill="y")
        samping.pack_propagate(False)
        tk.Label(samping, text="LangganIn", font=("Arial", 18, "bold"),
                 bg=SIDEBAR, fg=PUTIH).pack(anchor="w", padx=20, pady=(24, 0))
        tk.Label(samping, text="Pencatatan langganan", font=("Arial", 9),
                 bg=SIDEBAR, fg="#BDB1E8").pack(anchor="w", padx=20, pady=(0, 28))
        self.menu = {}
        for kode, teks in (("dashboard", "Dashboard"), ("ringkasan", "Ringkasan")):
            tombol = tk.Button(samping, text=teks, anchor="w", relief="flat", bd=0,
                               font=("Arial", 11, "bold"), fg=PUTIH, bg=SIDEBAR,
                               activebackground=MENU_AKTIF, activeforeground=PUTIH,
                               padx=20, pady=11, cursor="hand2",
                               command=lambda k=kode: self.tampilkan_halaman(k))
            tombol.pack(fill="x", padx=12, pady=3)
            self.menu[kode] = tombol

        # Area kanan: banner + halaman
        area = tk.Frame(self.root, bg=LATAR)
        area.pack(side="left", fill="both", expand=True)
        banner = tk.Frame(area, bg=UNGU)
        banner.pack(fill="x")
        self.lbl_judul = tk.Label(banner, font=("Arial", 20, "bold"), bg=UNGU, fg=PUTIH)
        self.lbl_judul.pack(anchor="w", padx=25, pady=(14, 0))
        self.lbl_subjudul = tk.Label(banner, font=("Arial", 10), bg=UNGU, fg="#E4DAFF")
        self.lbl_subjudul.pack(anchor="w", padx=25, pady=(0, 14))

        self.wadah = tk.Frame(area, bg=LATAR)
        self.wadah.pack(fill="both", expand=True)
        self.halaman = {"dashboard": tk.Frame(self.wadah, bg=LATAR),
                        "ringkasan": tk.Frame(self.wadah, bg=LATAR)}
        self._buat_dashboard(self.halaman["dashboard"])
        self._buat_ringkasan(self.halaman["ringkasan"])

    def _buat_dashboard(self, induk):
        """Halaman Dashboard: kartu info, form, pencarian, dan tabel."""
        # Tiga kartu info berwarna
        kartu = tk.Frame(induk, bg=LATAR)
        kartu.pack(fill="x", padx=20, pady=(14, 6))
        self.lbl_aktif = tk.Label(kartu, bg=KARTU_1, fg=TEKS, font=("Arial", 10, "bold"))
        self.lbl_tagihan = tk.Label(kartu, bg=KARTU_2, fg=TEKS, font=("Arial", 10, "bold"))
        self.lbl_tahunan = tk.Label(kartu, bg=KARTU_3, fg=TEKS, font=("Arial", 10, "bold"))
        for lbl in (self.lbl_aktif, self.lbl_tagihan, self.lbl_tahunan):
            lbl.pack(side="left", fill="x", expand=True, padx=6, ipady=10)

        isi = tk.Frame(induk, bg=LATAR)
        isi.pack(fill="both", expand=True, padx=20, pady=8)

        # Form di kiri (kartu putih)
        form = tk.Frame(isi, bg=PUTIH, padx=16, pady=14,
                        highlightbackground="#DCD3F3", highlightthickness=1)
        form.pack(side="left", anchor="n", padx=(0, 16))
        self.var_kategori = tk.StringVar()
        self.var_nama = tk.StringVar()
        self.var_harga = tk.StringVar()
        self.var_siklus = tk.StringVar()
        self.var_tanggal = tk.StringVar()

        tk.Label(form, text="Tambah / Kelola Langganan", bg=PUTIH, fg=UNGU,
                 font=("Arial", 12, "bold")).grid(row=0, column=0, columnspan=2,
                                                  sticky="w", pady=(0, 8))

        def label(teks, baris):
            """Pasang label teks di kolom kiri form pada baris tertentu."""
            tk.Label(form, text=teks, bg=PUTIH, fg=TEKS).grid(
                row=baris, column=0, sticky="w", pady=5, padx=(0, 10))

        label("Kategori:", 1)
        ttk.Combobox(form, textvariable=self.var_kategori, state="readonly",
                     values=list(KATEGORI.values())).grid(row=1, column=1)
        label("Nama Layanan:", 2)
        ttk.Entry(form, textvariable=self.var_nama).grid(row=2, column=1, sticky="ew")
        label("Harga (Rp):", 3)
        ttk.Entry(form, textvariable=self.var_harga).grid(row=3, column=1, sticky="ew")
        label("Siklus Tagihan:", 4)
        ttk.Combobox(form, textvariable=self.var_siklus, state="readonly",
                     values=["Bulanan", "Tahunan"]).grid(row=4, column=1)
        label("Jatuh Tempo:", 5)
        ttk.Entry(form, textvariable=self.var_tanggal).grid(row=5, column=1, sticky="ew")
        tk.Label(form, text="Format: dd-mm-yyyy, mis. 15-12-2026", bg=PUTIH,
                 fg="gray").grid(row=6, column=0, columnspan=2, sticky="w")

        baris1 = tk.Frame(form, bg=PUTIH)
        baris1.grid(row=7, column=0, columnspan=2, pady=(12, 4), sticky="w")
        self._tombol(baris1, "Tambah", self.aksi_tambah, UNGU).pack(side="left", padx=2)
        self._tombol(baris1, "Ubah", self.aksi_ubah, UNGU_MUDA, UNGU).pack(side="left", padx=2)
        self._tombol(baris1, "Hapus", self.aksi_hapus, MERAH_MUDA, MERAH_TEKS).pack(side="left", padx=2)
        baris2 = tk.Frame(form, bg=PUTIH)
        baris2.grid(row=8, column=0, columnspan=2, sticky="w")
        self._tombol(baris2, "Aktif / Nonaktif", self.aksi_toggle, UNGU_MUDA, UNGU).pack(side="left", padx=2)
        self._tombol(baris2, "Reset Form", self.reset_form, UNGU_MUDA, UNGU).pack(side="left", padx=2)

        # Pencarian + tabel di kanan
        kanan = tk.Frame(isi, bg=LATAR)
        kanan.pack(side="left", fill="both", expand=True)
        cari = tk.Frame(kanan, bg=LATAR)
        cari.pack(fill="x", pady=(0, 8))
        self.var_cari = tk.StringVar()
        self.var_filter = tk.StringVar(value=SEMUA)
        # Setiap ketikan di kolom cari langsung memanggil refresh (pencarian realtime)
        self.var_cari.trace_add("write", lambda *a: self.refresh())
        tk.Label(cari, text="Cari nama layanan:", bg=LATAR, fg=TEKS).pack(side="left")
        ttk.Entry(cari, textvariable=self.var_cari).pack(side="left", fill="x", expand=True, padx=8)
        kombo = ttk.Combobox(cari, textvariable=self.var_filter, state="readonly",
                             values=[SEMUA] + list(KATEGORI.values()))
        kombo.pack(side="left")
        kombo.bind("<<ComboboxSelected>>", lambda e: self.refresh())

        # Baris kontrol pengurutan: pilih kolom + tombol arah Naik/Turun
        urut = tk.Frame(kanan, bg=LATAR)
        urut.pack(fill="x", pady=(0, 8))
        self.var_urut = tk.StringVar()
        tk.Label(urut, text="Urutkan berdasarkan:", bg=LATAR, fg=TEKS).pack(side="left")
        kombo_urut = ttk.Combobox(urut, textvariable=self.var_urut, state="readonly",
                                  values=list(KOLOM_URUT), width=16)
        kombo_urut.pack(side="left", padx=8)
        kombo_urut.bind("<<ComboboxSelected>>", self.aksi_pilih_urut)
        self.btn_arah = self._tombol(urut, "Naik ▲", self.aksi_arah, UNGU)
        self.btn_arah.pack(side="left")

        self.kolom = [("nama", "Layanan", 110), ("kategori", "Kategori", 170),
                      ("siklus", "Siklus", 75), ("harga", "Harga", 95),
                      ("tanggal", "Jatuh Tempo", 100), ("sisa", "Sisa Hari", 85),
                      ("status", "Status", 75)]
        self.tabel = ttk.Treeview(kanan, columns=[k[0] for k in self.kolom],
                                  show="headings", selectmode="browse")
        for kode, judul, lebar in self.kolom:
            self.tabel.heading(kode, text=judul)
            self.tabel.column(kode, width=lebar, anchor="w")
        self.tabel.tag_configure("belang", background=BARIS_BELANG)
        self.tabel.pack(fill="both", expand=True)
        self.tabel.bind("<<TreeviewSelect>>", self.saat_pilih_baris)

    def _buat_ringkasan(self, induk):
        """Halaman Ringkasan: tabel per kategori dan kotak total keseluruhan."""
        kartu = tk.Frame(induk, bg=PUTIH, padx=20, pady=20,
                         highlightbackground="#DCD3F3", highlightthickness=1)
        kartu.pack(fill="x", padx=30, pady=(24, 0))
        self.tabel_ringkasan = ttk.Treeview(
            kartu, columns=("kategori", "jumlah", "bulan", "tahun"),
            show="headings", height=len(KATEGORI), selectmode="none")
        for kode, judul, lebar in (("kategori", "Kategori", 260),
                                   ("jumlah", "Jumlah", 150),
                                   ("bulan", "Pengeluaran/Bulan", 200),
                                   ("tahun", "Pengeluaran/Tahun", 200)):
            self.tabel_ringkasan.heading(kode, text=judul)
            self.tabel_ringkasan.column(kode, width=lebar, anchor="w")
        self.tabel_ringkasan.pack(fill="x")

        total = tk.Frame(induk, bg=KARTU_1, pady=14)
        total.pack(fill="x", padx=30, pady=18)
        self.lbl_total = tk.Label(total, bg=KARTU_1, fg=UNGU_TUA,
                                  font=("Arial", 14, "bold"))
        self.lbl_total.pack()
        self.lbl_rincian = tk.Label(total, bg=KARTU_1, fg=UNGU_TUA,
                                    font=("Arial", 12, "bold"))
        self.lbl_rincian.pack()
        # Keterangan agar arti total tidak ambigu
       
    # ---------- Navigasi halaman ----------
    def tampilkan_halaman(self, nama):
        """Tampilkan halaman 'dashboard' atau 'ringkasan' dan tandai menunya."""
        for kode, frame in self.halaman.items():
            frame.pack_forget()
            self.menu[kode].config(bg=MENU_AKTIF if kode == nama else SIDEBAR)
        self.lbl_judul.config(text=JUDUL_HALAMAN[nama][0])
        self.lbl_subjudul.config(text=JUDUL_HALAMAN[nama][1])
        if nama == "ringkasan":
            self.isi_ringkasan()
        self.halaman[nama].pack(fill="both", expand=True)

    def isi_ringkasan(self):
        """Isi tabel ringkasan per kategori dan total keseluruhan."""
        self.tabel_ringkasan.delete(*self.tabel_ringkasan.get_children())
        baris = self.manager.ringkas_per_kategori()
        for label, jumlah, bulan, tahun in baris:
            self.tabel_ringkasan.insert("", "end", values=(
                label, f"{jumlah} langganan", rupiah(bulan), rupiah(tahun)))
        total = total_pengeluaran(*self.manager.data)   # *args: semua langganan dikirim sebagai argumen
        bulanan = sum(b[2] for b in baris)
        tahunan = sum(b[3] for b in baris)
        self.lbl_total.config(text=f"TOTAL TAGIHAN AKTIF: {rupiah(total)}")
        self.lbl_rincian.config(
            text=f"Bulanan: {rupiah(bulanan)}  |  Tahunan: {rupiah(tahunan)}")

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
        daftar = self.manager.filter_data(kategori=kunci)                # 1. filter kategori (**kwargs)
        daftar = self.manager.cari(self.var_cari.get().strip(), daftar)  # 2. cari kata kunci
        if self.urut_kolom:                                              # 3. urutkan (merge sort)
            # "Sisa Hari" diurutkan lewat tanggal jatuh tempo (hasilnya setara)
            kolom = "tanggal" if self.urut_kolom == "sisa" else self.urut_kolom
            daftar = self.manager.urutkan(kolom, self.urut_desc, daftar)
        self.tabel.delete(*self.tabel.get_children())   # kosongkan tabel lalu isi ulang
        for i, l in enumerate(daftar):
            sisa = f"{l.hitung_sisa_hari()} hari" if l.aktif else "-"
            self.tabel.insert("", "end", iid=str(l.id),
                              tags=("belang",) if i % 2 else (), values=(
                l.nama, l.get_label_kategori(), l.get_siklus(), rupiah(l.harga),
                l.tanggal.strftime(FORMAT_TANGGAL), sisa,
                "Aktif" if l.aktif else "Nonaktif"))
        aktif, tagihan, tahunan = self.manager.ringkas_dashboard()
        self.lbl_aktif.config(text=f"Langganan aktif: {aktif} dari {len(self.manager.data)}")
        self.lbl_tagihan.config(text=f"Tagihan bulan ini: {rupiah(tagihan)}")
        self.lbl_tahunan.config(text=f"Total langganan tahunan: {rupiah(tahunan)}")
        self._perbarui_penanda_urut()

    def _perbarui_penanda_urut(self):
        """Sinkronkan pilihan kolom pengurutan dan teks tombol arah (Naik/Turun)."""
        self.var_urut.set(KODE_KE_LABEL_URUT.get(self.urut_kolom, ""))
        self.btn_arah.config(text="Turun ▼" if self.urut_desc else "Naik ▲")

    def reset_form(self):
        """Kosongkan form dan batalkan pilihan baris."""
        self.tabel.selection_remove(self.tabel.selection())
        for var in (self.var_kategori, self.var_nama, self.var_harga,
                    self.var_siklus, self.var_tanggal):
            var.set("")

    def saat_pilih_baris(self, event=None):
        """Klik baris tabel -> isi form dengan data baris tersebut."""
        id_l = self._id_terpilih()
        for l in self.manager.data:
            if l.id == id_l:
                self.var_kategori.set(l.get_label_kategori())
                self.var_nama.set(l.nama)
                self.var_harga.set(str(int(l.harga)))
                self.var_siklus.set(l.get_siklus())
                self.var_tanggal.set(l.tanggal.strftime(FORMAT_TANGGAL))

    # ---------- Aksi tombol ----------
    def aksi_pilih_urut(self, event=None):
        """Kolom pengurutan dipilih dari daftar; arah urutan dipertahankan."""
        self.urut_kolom = KOLOM_URUT[self.var_urut.get()]
        self.refresh()

    def aksi_arah(self):
        """Tombol Naik/Turun: balik arah urutan pada kolom yang dipilih."""
        if self.urut_kolom is None:
            messagebox.showwarning("Peringatan", "Pilih dulu kolom pengurutan!")
            return
        self.urut_desc = not self.urut_desc
        self.refresh()

    def aksi_tambah(self):
        """Tambah langganan baru dari isi form."""
        try:
            baru = self.manager.tambah(**self._baca_form())   # isi form dikirim sebagai **kwargs
        except ValueError as e:                               # input tidak valid -> tampilkan pesan, tidak crash
            messagebox.showwarning("Peringatan", str(e))
            return
        self.refresh()
        self.reset_form()
        messagebox.showinfo("Berhasil", f'Langganan "{baru.nama}" ditambahkan.')

    def aksi_ubah(self):
        """Ubah langganan yang dipilih di tabel."""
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
        """Hapus langganan yang dipilih (dengan konfirmasi)."""
        id_l = self._id_terpilih()
        if id_l is None:
            messagebox.showwarning("Peringatan", "Pilih dulu langganan di tabel!")
            return
        if messagebox.askyesno("Konfirmasi", "Hapus langganan yang dipilih?"):
            try:
                self.manager.hapus(id_l)
            except ValueError as e:
                messagebox.showwarning("Peringatan", str(e))
                return
            self.refresh()
            self.reset_form()

    def aksi_toggle(self):
        """Balik status aktif/nonaktif langganan yang dipilih."""
        id_l = self._id_terpilih()
        if id_l is None:
            messagebox.showwarning("Peringatan", "Pilih dulu langganan di tabel!")
            return
        try:
            self.manager.toggle_aktif(id_l)
        except ValueError as e:
            messagebox.showwarning("Peringatan", str(e))
            return
        self.refresh()