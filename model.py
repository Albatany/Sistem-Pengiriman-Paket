"""Data dan aturan: class error, interface Serializable, aturan status, Kontak, RiwayatStatus, dan Paket."""
import math
from abc import ABC, abstractmethod


# [MATERI] Inheritance and Hierarchy Class: empat error khusus turun dari satu induk PengirimanError.
# [MATERI] Template Method and Exception Handling: error buatan sendiri, ditangkap sekali di AplikasiCLI.
class PengirimanError(Exception):
    """Induk semua kesalahan yang pesannya boleh ditampilkan ke pengguna."""


class ValidasiError(PengirimanError):
    """Data masukan melanggar aturan (kosong, format salah, berat berlebih)."""


class PaketTidakDitemukanError(PengirimanError):
    """Resi yang dicari tidak ada di paket.csv."""


class TransisiStatusError(PengirimanError):
    """Perubahan status tidak mengikuti urutan yang sah."""


class PenyimpananError(PengirimanError):
    """Berkas CSV tidak bisa dibaca atau ditulis."""


# [MATERI] Abstract Class and Interface: interface murni, hanya satu method abstrak tanpa isi.
class Serializable(ABC):
    """Kontrak: objek bisa diubah menjadi satu baris CSV."""

    @abstractmethod
    def ke_baris(self) -> dict:
        """Kembalikan dict {nama_kolom: nilai} untuk ditulis ke CSV."""


# Status disimpan sebagai teks. Kunci = status asal, isi = status tujuan yang sah.
TRANSISI_SAH = {
    "DITERIMA": ["DALAM_PERJALANAN"],
    "DALAM_PERJALANAN": ["DALAM_PENGANTARAN"],
    "DALAM_PENGANTARAN": ["TERKIRIM", "GAGAL_KIRIM"],
    "TERKIRIM": [],
    "GAGAL_KIRIM": ["DALAM_PENGANTARAN", "DIRETUR"],
    "DIRETUR": [],
}

# Keterangan riwayat yang dipakai jika pengguna tidak mengisi keterangan.
LABEL_STATUS = {
    "DITERIMA": "Paket diterima di gudang asal",
    "DALAM_PERJALANAN": "Paket dalam perjalanan ke kota tujuan",
    "DALAM_PENGANTARAN": "Paket dibawa kurir ke alamat penerima",
    "TERKIRIM": "Paket sudah diterima penerima",
    "GAGAL_KIRIM": "Pengantaran gagal",
    "DIRETUR": "Paket dikembalikan ke pengirim",
}


def rupiah(nilai):
    """Format bilangan bulat menjadi teks rupiah, misalnya 23000 menjadi 'Rp 23.000'."""
    return "Rp " + f"{nilai:,}".replace(",", ".")


def wajib_isi(teks, nama_isian):
    """Kembalikan teks tanpa spasi di tepi. Tolak jika kosong."""
    teks = (teks or "").strip()
    if not teks:
        raise ValidasiError(f"{nama_isian} tidak boleh kosong.")
    return teks


def cek_telepon(teks):
    """Telepon harus 8 sampai 15 digit angka, boleh diawali tanda +."""
    teks = (teks or "").strip()
    angka = teks[1:] if teks.startswith("+") else teks
    # isascii() menolak digit aksara lain yang tetap lolos isdigit()
    if not (angka.isascii() and angka.isdigit() and 8 <= len(angka) <= 15):
        raise ValidasiError(f"Telepon '{teks}' harus 8 sampai 15 digit angka (boleh diawali +).")
    return teks


def cek_status(status):
    """Tolak status yang tidak ada di TRANSISI_SAH (misalnya salah ketik di CSV)."""
    if status not in TRANSISI_SAH:
        raise ValidasiError(f"Status '{status}' tidak dikenal.")
    return status


# [MATERI] Encapsulation: atribut terlindung _nama, _telepon, _alamat hanya bisa dibaca lewat property.
class Kontak:
    """Nama, telepon, dan alamat satu orang. Tidak bisa diubah setelah dibuat."""

    def __init__(self, nama, telepon, alamat):
        self._nama = wajib_isi(nama, "Nama")
        self._telepon = cek_telepon(telepon)
        self._alamat = wajib_isi(alamat, "Alamat")

    @property
    def nama(self):
        return self._nama

    @property
    def telepon(self):
        return self._telepon

    @property
    def alamat(self):
        return self._alamat


# [MATERI] Hubungan Antar Kelas (is-a dan has-a): RiwayatStatus is-a Serializable.
class RiwayatStatus(Serializable):
    """Catatan satu perubahan status. Hanya punya getter, jadi tidak bisa diubah setelah dibuat."""

    KOLOM = ["resi", "waktu", "status", "keterangan"]

    def __init__(self, resi, status, waktu, keterangan):
        self.__resi = resi
        self.__status = cek_status(status)
        self.__waktu = waktu
        self.__keterangan = keterangan or LABEL_STATUS[status]

    @property
    def resi(self):
        return self.__resi

    @property
    def status(self):
        return self.__status

    @property
    def waktu(self):
        return self.__waktu

    @property
    def keterangan(self):
        return self.__keterangan

    def ke_baris(self):
        return {"resi": self.__resi, "waktu": self.__waktu.isoformat(timespec="seconds"),
                "status": self.__status, "keterangan": self.__keterangan}

    def ringkasan(self):
        return f"{self.__waktu:%Y-%m-%d %H:%M}  {self.__status:<18} {self.__keterangan}"


# [MATERI] Hubungan Antar Kelas (is-a dan has-a): Paket is-a Serializable dan has-a dua Kontak.
class Paket(Serializable):
    """Satu kiriman. Menjaga aturan data paket dan menjadi satu-satunya jalan mengubah status."""

    KOLOM = ["resi", "pengirim_nama", "pengirim_telepon", "pengirim_alamat",
             "penerima_nama", "penerima_telepon", "penerima_alamat", "deskripsi",
             "berat_kg", "nilai_barang", "kode_layanan", "biaya", "status",
             "dibuat_pada", "diperbarui_pada"]

    def __init__(self, resi, pengirim, penerima, deskripsi, berat_kg, nilai_barang,
                 kode_layanan, dibuat_pada, biaya=0, status="DITERIMA", diperbarui_pada=None):
        # [MATERI] Encapsulation: __resi dan __status privat tanpa setter; data lain lewat setter bervalidasi.
        self.__resi = resi
        self.__pengirim = pengirim
        self.__penerima = penerima
        self.deskripsi = deskripsi          # lewat setter, jadi ikut divalidasi
        self.berat_kg = berat_kg
        self.nilai_barang = nilai_barang
        self.__kode_layanan = kode_layanan
        self.__dibuat_pada = dibuat_pada
        self.__status = cek_status(status)
        self.__diperbarui_pada = diperbarui_pada or dibuat_pada
        self.tetapkan_biaya(biaya)

    @property
    def resi(self):
        return self.__resi

    @property
    def pengirim(self):
        return self.__pengirim

    @property
    def penerima(self):
        return self.__penerima

    @property
    def kode_layanan(self):
        return self.__kode_layanan

    @property
    def dibuat_pada(self):
        return self.__dibuat_pada

    @property
    def diperbarui_pada(self):
        return self.__diperbarui_pada

    @property
    def biaya(self):
        return self._biaya

    @property
    def status(self):
        return self.__status

    @property
    def deskripsi(self):
        return self._deskripsi

    @deskripsi.setter
    def deskripsi(self, nilai):
        self._deskripsi = wajib_isi(nilai, "Deskripsi")

    @property
    def berat_kg(self):
        return self._berat_kg

    @berat_kg.setter
    def berat_kg(self, nilai):
        # isfinite menolak "inf" dan "nan" yang lolos dari float()
        if not (math.isfinite(nilai) and nilai > 0):
            raise ValidasiError("Berat harus lebih dari 0 kg.")
        self._berat_kg = nilai

    @property
    def nilai_barang(self):
        return self._nilai_barang

    @nilai_barang.setter
    def nilai_barang(self, nilai):
        if nilai < 0:
            raise ValidasiError("Nilai barang tidak boleh negatif.")
        self._nilai_barang = nilai

    def tetapkan_biaya(self, biaya):
        """Simpan biaya hasil Layanan.hitung_biaya. Paket tidak menghitung tarif sendiri."""
        if biaya < 0:
            raise ValidasiError("Biaya tidak boleh negatif.")
        self._biaya = biaya

    def ubah_status(self, status_baru, keterangan, waktu):
        """Satu-satunya jalan mengubah status. Mengembalikan baris riwayat untuk disimpan."""
        sah = TRANSISI_SAH[self.__status]
        if status_baru not in sah:
            daftar = ", ".join(sah) or "tidak ada (status akhir)"
            raise TransisiStatusError(f"Status {self.__status} tidak bisa diubah ke {status_baru}. "
                                      f"Status sah berikutnya: {daftar}.")
        self.__status = status_baru
        self.__diperbarui_pada = waktu
        return RiwayatStatus(self.__resi, status_baru, waktu, keterangan)

    def ke_baris(self):
        return {
            "resi": self.__resi,
            "pengirim_nama": self.__pengirim.nama,
            "pengirim_telepon": self.__pengirim.telepon,
            "pengirim_alamat": self.__pengirim.alamat,
            "penerima_nama": self.__penerima.nama,
            "penerima_telepon": self.__penerima.telepon,
            "penerima_alamat": self.__penerima.alamat,
            "deskripsi": self._deskripsi,
            "berat_kg": self._berat_kg,
            "nilai_barang": self._nilai_barang,
            "kode_layanan": self.__kode_layanan,
            "biaya": self._biaya,
            "status": self.__status,
            "dibuat_pada": self.__dibuat_pada.isoformat(timespec="seconds"),
            "diperbarui_pada": self.__diperbarui_pada.isoformat(timespec="seconds"),
        }

    def ringkasan(self):
        return (f"{self.__resi}  {self.__kode_layanan}  {self._berat_kg:>5} kg  "
                f"{rupiah(self._biaya):>10}  {self.__status:<18} {self.__penerima.nama}")
