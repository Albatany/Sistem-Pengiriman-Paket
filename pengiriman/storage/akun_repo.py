"""Penyimpanan akun di akun.csv."""
from pengiriman.exceptions import ValidasiError
from pengiriman.models.akun import Admin, Akun, Pengirim
from pengiriman.models.kontak import Kontak
from pengiriman.storage.csv_repo import CsvRepository


class AkunRepository(CsvRepository):
    """Satu baris akun.csv = satu objek Admin atau Pengirim, ditentukan kolom peran."""

    def __init__(self, jalur):
        super().__init__(jalur, Akun.KOLOM)

    def _dari_baris(self, baris):
        if baris["peran"] == Admin.PERAN:
            return Admin(baris["username"], baris["hash_sandi"], baris["nama"])
        if baris["peran"] == Pengirim.PERAN:
            kontak = Kontak(baris["nama"], baris["telepon"], baris["alamat"])
            return Pengirim(baris["username"], baris["hash_sandi"], kontak)
        raise ValidasiError(f"Peran '{baris['peran']}' tidak dikenal.")

    def cari(self, username):
        """Akun dengan username ini, atau None jika tidak ada."""
        for akun in self.muat_semua():
            if akun.username == username.strip():
                return akun
        return None
