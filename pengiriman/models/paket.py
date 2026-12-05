"""Paket kiriman: data, validasi, dan satu-satunya jalan untuk mengubah status."""
import math

from pengiriman.exceptions import TransisiStatusError, ValidasiError
from pengiriman.interfaces import Serializable
from pengiriman.models.kontak import wajib_isi
from pengiriman.models.status import TRANSISI_SAH, RiwayatStatus, cek_status


def cek_berat(berat_kg) -> float:
    """Berat harus angka wajar lebih dari 0. isfinite menolak 'inf' dan 'nan' yang lolos dari float()."""
    if not (math.isfinite(berat_kg) and berat_kg > 0):
        raise ValidasiError("Berat harus lebih dari 0 kg.")
    return berat_kg


def cek_nilai_barang(nilai) -> int:
    if nilai < 0:
        raise ValidasiError("Nilai barang tidak boleh negatif.")
    return nilai


class Paket(Serializable):
    """Satu kiriman milik satu akun pengirim. Menjaga aturan data paket dan perubahan statusnya."""

    KOLOM = ["resi", "pemilik", "pengirim_nama", "pengirim_telepon", "pengirim_alamat",
             "penerima_nama", "penerima_telepon", "penerima_alamat", "deskripsi",
             "berat_kg", "nilai_barang", "kode_layanan", "biaya", "status",
             "dibuat_pada", "diperbarui_pada"]

    def __init__(self, resi, pemilik, pengirim, penerima, deskripsi, berat_kg, nilai_barang,
                 kode_layanan, dibuat_pada, biaya=0, status="DITERIMA", diperbarui_pada=None):
        # data yang tidak boleh diubah dari luar disimpan privat (dua garis bawah) dan tidak punya setter
        self.__resi = resi
        self.__pemilik = wajib_isi(pemilik, "Pemilik paket")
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
    def pemilik(self):
        """Username akun pengirim yang membuat paket ini."""
        return self.__pemilik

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
        self._berat_kg = cek_berat(nilai)

    @property
    def nilai_barang(self):
        return self._nilai_barang

    @nilai_barang.setter
    def nilai_barang(self, nilai):
        self._nilai_barang = cek_nilai_barang(nilai)

    def tetapkan_biaya(self, biaya):
        """Simpan biaya hasil Layanan.hitung_biaya. Paket tidak menghitung tarif sendiri."""
        if biaya < 0:
            raise ValidasiError("Biaya tidak boleh negatif.")
        self._biaya = biaya

    def ubah_status(self, status_baru, keterangan, waktu) -> RiwayatStatus:
        """Satu-satunya jalan mengubah status. Mengembalikan baris riwayat untuk disimpan."""
        sah = TRANSISI_SAH[self.__status]
        if status_baru not in sah:
            daftar = ", ".join(sah) or "tidak ada (status akhir)"
            raise TransisiStatusError(f"Status {self.__status} tidak bisa diubah ke {status_baru}. "
                                      f"Status sah berikutnya: {daftar}.")
        self.__status = status_baru
        self.__diperbarui_pada = waktu
        return RiwayatStatus(self.__resi, status_baru, waktu, keterangan)

    def ke_baris(self) -> dict:
        return {
            "resi": self.__resi,
            "pemilik": self.__pemilik,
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
