from pengiriman.models.akun import Akun, buat_akun
from pengiriman.models.kontak import Kontak
from pengiriman.storage.csv_repo import CsvRepository


class AkunRepository(CsvRepository):
    def __init__(self, jalur):
        super().__init__(jalur, Akun.KOLOM)

    def _dari_baris(self, baris):
        kontak = Kontak(baris["nama"], baris["telepon"], baris["alamat"])
        return buat_akun(baris["peran"], baris["username"], baris["hash_sandi"], kontak)

    def cari(self, username):
        username = username.strip().lower()
        for akun in self.muat_semua():
            if akun.username == username:
                return akun
        return None

    def simpan(self, akun):
        semua = self.muat_semua()
        daftar_username = [a.username for a in semua]
        if akun.username in daftar_username:
            semua[daftar_username.index(akun.username)] = akun
        else:
            semua.append(akun)
        self.simpan_semua(semua)
