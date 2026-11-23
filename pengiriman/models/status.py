"""Status pengiriman, aturan perpindahannya, dan catatan riwayat status."""
from datetime import datetime
from enum import Enum

from pengiriman.interfaces import Serializable


class StatusPengiriman(Enum):
    """Tahap pengiriman. Nama anggota (misalnya DITERIMA) yang disimpan di CSV, nilainya label untuk manusia."""

    DITERIMA = "Paket diterima di gudang asal"
    DALAM_PERJALANAN = "Paket dalam perjalanan ke kota tujuan"
    DALAM_PENGANTARAN = "Paket dibawa kurir ke alamat penerima"
    TERKIRIM = "Paket sudah diterima penerima"
    GAGAL_KIRIM = "Pengantaran gagal"
    DIRETUR = "Paket dikembalikan ke pengirim"

    def tujuan_sah(self) -> list:
        """Status yang boleh dituju dari status ini. Daftar kosong berarti status akhir."""
        return TRANSISI_SAH[self]

    def bisa_ke(self, tujuan) -> bool:
        """True jika perpindahan dari status ini ke tujuan diizinkan."""
        return tujuan in self.tujuan_sah()


# Ditulis di luar Enum karena setiap atribut di dalam Enum otomatis menjadi anggota status.
TRANSISI_SAH = {
    StatusPengiriman.DITERIMA: [StatusPengiriman.DALAM_PERJALANAN],
    StatusPengiriman.DALAM_PERJALANAN: [StatusPengiriman.DALAM_PENGANTARAN],
    StatusPengiriman.DALAM_PENGANTARAN: [StatusPengiriman.TERKIRIM, StatusPengiriman.GAGAL_KIRIM],
    StatusPengiriman.GAGAL_KIRIM: [StatusPengiriman.DALAM_PENGANTARAN, StatusPengiriman.DIRETUR],
    StatusPengiriman.TERKIRIM: [],
    StatusPengiriman.DIRETUR: [],
}


# [MATERI] 8. Encapsulation lanjutan: RiwayatStatus hanya punya getter, jadi catatan riwayat tidak bisa diubah setelah dibuat.
class RiwayatStatus(Serializable):
    """Catatan satu perubahan status sebuah paket. Satu objek = satu baris riwayat_status.csv."""

    KOLOM = ["resi", "waktu", "status", "keterangan"]

    def __init__(self, resi, status, waktu, keterangan):
        self.__resi = resi
        self.__status = status
        self.__waktu = waktu
        self.__keterangan = keterangan or status.value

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

    def ke_baris(self) -> dict:
        return {
            "resi": self.__resi,
            "waktu": self.__waktu.isoformat(timespec="seconds"),
            "status": self.__status.name,
            "keterangan": self.__keterangan,
        }

    @classmethod
    def dari_baris(cls, baris):
        return cls(baris["resi"], StatusPengiriman[baris["status"]],
                   datetime.fromisoformat(baris["waktu"]), baris["keterangan"])

    def ringkasan(self) -> str:
        return f"{self.__waktu:%Y-%m-%d %H:%M}  {self.__status.name:<18} {self.__keterangan}"
