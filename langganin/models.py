"""Model data: class Langganan beserta turunannya """
from datetime import date   # library datetime: objek tanggal jatuh tempo & hitung sisa hari

# Daftar kategori: kunci disimpan di file, label ditampilkan di UI
KATEGORI = {
    "STREAMING": "Streaming & Hiburan",
    "INTERNET": "Internet & Komunikasi",
    "CLOUD": "Penyimpanan & Cloud",
    "PRODUKTIVITAS": "Produktivitas & Edukasi",
    "GAME": "Game & Aplikasi",
}

# Urutan kolom pada file CSV (juga menjadi header)
KOLOM = ["id", "siklus", "nama", "kategori", "harga", "tanggal", "aktif"]


class Langganan:
    """Kelas induk: satu data langganan digital."""

    def __init__(self, id, nama, kategori, harga, tanggal, aktif=True):
        """Simpan atribut data; id dan harga dikonversi ke tipe angka."""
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
        """Label kategori yang enak dibaca (mis. 'Streaming & Hiburan')."""
        return KATEGORI[self.kategori]

    def to_row(self):
        """Ubah objek menjadi list untuk ditulis ke CSV (urutan sesuai KOLOM)."""
        return [self.id, self.get_siklus(), self.nama, self.kategori,
                self.harga, self.tanggal.isoformat(), self.aktif]


class LanggananBulanan(Langganan):
    """Langganan dengan tagihan tiap bulan (turunan Langganan)."""

    def get_siklus(self):
        """Siklus tagihan: Bulanan."""
        return "Bulanan"

    def hitung_biaya_bulanan(self):
        """Seluruh harga masuk ke kolom bulanan."""
        return self.harga


class LanggananTahunan(Langganan):
    """Langganan dengan tagihan tiap tahun (turunan Langganan)."""

    def get_siklus(self):
        """Siklus tagihan: Tahunan."""
        return "Tahunan"

    def hitung_biaya_tahunan(self):
        """Seluruh harga masuk ke kolom tahunan."""
        return self.harga


def buat_langganan(siklus, *args, **kwargs):
    """Factory: buat objek Bulanan/Tahunan sesuai teks siklus.

    *args dan **kwargs diteruskan apa adanya ke constructor kelas yang dipilih.
    """
    kelas = LanggananTahunan if siklus == "Tahunan" else LanggananBulanan
    return kelas(*args, **kwargs)
