"""Proses login: mencocokkan username dan kata sandi dengan akun.csv."""
from pengiriman.exceptions import LoginGagalError


class AuthService:
    """Memeriksa login. Pesan gagal sengaja sama untuk username dan sandi salah, supaya tidak membocorkan akun."""

    def __init__(self, akun_repo):
        self._akun_repo = akun_repo

    def login(self, username, sandi):
        """Kembalikan objek Admin atau Pengirim jika cocok, atau lempar LoginGagalError."""
        akun = self._akun_repo.cari(username)
        if akun is None or not akun.cocokkan_sandi(sandi):
            raise LoginGagalError("Username atau kata sandi salah.")
        return akun
