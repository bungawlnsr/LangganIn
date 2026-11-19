"""Model data: class Langganan beserta turunannya (hasil port dari tugas PBO)."""
from datetime import date

# Daftar kategori: kunci disimpan di file, label ditampilkan di UI
KATEGORI = {
    "STREAMING": "Streaming & Hiburan",
    "INTERNET": "Internet & Komunikasi",
    "CLOUD": "Penyimpanan & Cloud",
    "PRODUKTIVITAS": "Produktivitas & Edukasi",
    "GAME": "Game & Aplikasi",
}

KOLOM = ["id", "siklus", "nama", "kategori", "harga", "tanggal", "aktif"]


class Langganan:
    """Kelas induk: satu data langganan digital."""

    def __init__(self, id, nama, kategori, harga, tanggal, aktif=True):
        self.id = int(id)
        self.nama = nama            # nama layanan, mis. Netflix
        self.kategori = kategori    # kunci kategori, mis. STREAMING
        self.harga = float(harga)   # harga sesuai yang diinput
        self.tanggal = tanggal      # objek date: jatuh tempo tagihan
        self.aktif = aktif          # True = aktif, False = nonaktif

    def get_siklus(self):
        """Nama siklus tagihan (ditimpa oleh kelas turunan)."""
        return "-"

    def hitung_biaya_bulanan(self):
        """Biaya bulanan (ditimpa oleh kelas turunan)."""
        return 0

    def hitung_biaya_tahunan(self):
        """Biaya tahunan (ditimpa oleh kelas turunan)."""
        return 0

    def hitung_sisa_hari(self):
        """Selisih hari dari hari ini sampai jatuh tempo."""
        return (self.tanggal - date.today()).days

    def get_label_kategori(self):
        """Label kategori yang enak dibaca."""
        return KATEGORI[self.kategori]

    def to_row(self):
        """Ubah objek menjadi list untuk ditulis ke CSV."""
        return [self.id, self.get_siklus(), self.nama, self.kategori,
                self.harga, self.tanggal.isoformat(), self.aktif]


class LanggananBulanan(Langganan):
    """Langganan dengan tagihan tiap bulan."""

    def get_siklus(self):
        return "Bulanan"

    def hitung_biaya_bulanan(self):
        return self.harga


class LanggananTahunan(Langganan):
    """Langganan dengan tagihan tiap tahun."""

    def get_siklus(self):
        return "Tahunan"

    def hitung_biaya_tahunan(self):
        return self.harga


def buat_langganan(siklus, *args, **kwargs):
    """Buat objek Bulanan/Tahunan sesuai teks siklus."""
    kelas = LanggananTahunan if siklus == "Tahunan" else LanggananBulanan
    return kelas(*args, **kwargs)
