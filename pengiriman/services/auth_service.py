from pengiriman.exceptions import LoginGagalError


class AuthService:
    def __init__(self, akun_repo):
        self._akun_repo = akun_repo

    def login(self, username, sandi):
        akun = self._akun_repo.cari(username)
        if akun is None or not akun.cocokkan_sandi(sandi):
            raise LoginGagalError("Username atau kata sandi salah.")
        return akun
