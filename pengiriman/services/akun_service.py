from pengiriman.exceptions import LoginGagalError, ValidasiError
from pengiriman.models.akun import Pengguna, cek_sandi, cek_username, hash_sandi
from pengiriman.models.kontak import Kontak


class AkunService:
    def __init__(self, akun_repo):
        self._akun_repo = akun_repo

    def login(self, username, sandi):
        akun = self._akun_repo.cari(username)
        if akun is None or not akun.cocokkan_sandi(sandi):
            raise LoginGagalError("Username atau kata sandi salah.")
        return akun

    def cek_username_baru(self, username) -> str:
        username = cek_username(username)
        if self._akun_repo.cari(username) is not None:
            raise ValidasiError(f"Username '{username}' sudah dipakai.")
        return username

    def daftar(self, username, sandi, data_kontak):
        # akun dari pendaftaran selalu Pengguna; hanya admin yang bisa menaikkan peran
        akun = Pengguna(self.cek_username_baru(username), hash_sandi(cek_sandi(sandi)), Kontak(*data_kontak))
        self._akun_repo.simpan(akun)
        return akun

    def semua_akun(self) -> list:
        return self._akun_repo.muat_semua()

    def cari(self, username):
        akun = self._akun_repo.cari(username)
        if akun is None:
            raise ValidasiError(f"Akun '{username.strip()}' tidak ditemukan.")
        return akun

    def ubah_peran(self, admin, username, peran_baru):
        akun = self.cari(username)
        if akun.username == admin.username:
            raise ValidasiError("Admin tidak bisa mengubah peran akunnya sendiri.")
        if akun.PERAN == peran_baru:
            raise ValidasiError(f"Akun '{akun.username}' sudah berperan {peran_baru.capitalize()}.")
        akun_baru = akun.ganti_peran(peran_baru)
        self._akun_repo.simpan(akun_baru)
        return akun_baru
