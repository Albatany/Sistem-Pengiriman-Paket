import hashlib
from abc import abstractmethod

from pengiriman.exceptions import ValidasiError
from pengiriman.interfaces import Serializable
from pengiriman.models.kontak import wajib_isi


def hash_sandi(sandi) -> str:
    return hashlib.sha256(sandi.encode("utf-8")).hexdigest()


def cek_username(teks) -> str:
    teks = (teks or "").strip().lower()
    if not (teks.isascii() and teks.isalnum() and 3 <= len(teks) <= 20):
        raise ValidasiError("Username harus 3 sampai 20 huruf atau angka, tanpa spasi.")
    return teks


def cek_sandi(sandi) -> str:
    if len(sandi) < 6:
        raise ValidasiError("Kata sandi minimal 6 karakter.")
    return sandi


class Akun(Serializable):
    KOLOM = ["username", "hash_sandi", "peran", "nama", "telepon", "alamat"]
    PERAN = ""

    def __init__(self, username, hash_sandi, kontak):
        self.__username = cek_username(username)
        self.__hash_sandi = wajib_isi(hash_sandi, "Hash kata sandi")
        self.__kontak = kontak

    @property
    def username(self):
        return self.__username

    @property
    def nama(self):
        return self.__kontak.nama

    @property
    def kontak(self):
        return self.__kontak

    def cocokkan_sandi(self, sandi) -> bool:
        return hash_sandi(sandi) == self.__hash_sandi

    def ganti_peran(self, peran):
        # akun baru dengan peran lain, tetapi username, sandi, dan kontak tetap sama
        return buat_akun(peran, self.__username, self.__hash_sandi, self.__kontak)

    @abstractmethod
    def boleh_akses(self, paket) -> bool:
        pass

    def ke_baris(self) -> dict:
        return {"username": self.__username, "hash_sandi": self.__hash_sandi, "peran": self.PERAN,
                "nama": self.__kontak.nama, "telepon": self.__kontak.telepon, "alamat": self.__kontak.alamat}


class Admin(Akun):
    PERAN = "admin"

    def boleh_akses(self, paket) -> bool:
        return True


class Pengguna(Akun):
    PERAN = "pengguna"

    def boleh_akses(self, paket) -> bool:
        return paket.pemilik == self.username


DAFTAR_PERAN = {"admin": Admin, "pengguna": Pengguna}


def buat_akun(peran, username, hash_sandi, kontak) -> Akun:
    kelas = DAFTAR_PERAN.get(peran)
    if kelas is None:
        raise ValidasiError(f"Peran '{peran}' tidak dikenal. Pilihan: {', '.join(DAFTAR_PERAN)}.")
    return kelas(username, hash_sandi, kontak)
