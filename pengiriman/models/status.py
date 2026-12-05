"""Aturan perpindahan status pengiriman dan catatan riwayat status."""
from pengiriman.exceptions import ValidasiError
from pengiriman.interfaces import Serializable

# Kunci = status asal, isi = status tujuan yang sah. Urutan kunci juga dipakai untuk nomor status di menu admin.
TRANSISI_SAH = {
    "DITERIMA": ["DALAM_PERJALANAN"],
    "DALAM_PERJALANAN": ["DALAM_PENGANTARAN"],
    "DALAM_PENGANTARAN": ["TERKIRIM", "GAGAL_KIRIM"],
    "TERKIRIM": [],
    "GAGAL_KIRIM": ["DALAM_PENGANTARAN", "DIRETUR"],
    "DIRETUR": [],
}

# Keterangan riwayat yang dipakai jika admin tidak mengisi keterangan.
LABEL_STATUS = {
    "DITERIMA": "Paket diterima di gudang asal",
    "DALAM_PERJALANAN": "Paket dalam perjalanan ke kota tujuan",
    "DALAM_PENGANTARAN": "Paket dibawa kurir ke alamat penerima",
    "TERKIRIM": "Paket sudah diterima penerima",
    "GAGAL_KIRIM": "Pengantaran gagal",
    "DIRETUR": "Paket dikembalikan ke pengirim",
}


def cek_status(status) -> str:
    """Tolak status yang tidak ada di TRANSISI_SAH (misalnya salah ketik di CSV)."""
    if status not in TRANSISI_SAH:
        raise ValidasiError(f"Status '{status}' tidak dikenal.")
    return status


class RiwayatStatus(Serializable):
    """Catatan satu perubahan status. Hanya punya getter, jadi riwayat tidak bisa diubah setelah dibuat."""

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

    def ke_baris(self) -> dict:
        return {"resi": self.__resi, "waktu": self.__waktu.isoformat(timespec="seconds"),
                "status": self.__status, "keterangan": self.__keterangan}
