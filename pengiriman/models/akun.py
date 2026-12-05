"""Akun pengguna: Admin (pengelola) dan Pengirim (pelanggan). Keduanya turunan Akun."""
import hashlib
from abc import abstractmethod

from pengiriman.interfaces import Serializable
from pengiriman.models.kontak import wajib_isi


def hash_sandi(sandi) -> str:
    """Kata sandi disimpan sebagai hash SHA-256 (satu arah), bukan teks aslinya."""
    return hashlib.sha256(sandi.encode("utf-8")).hexdigest()


class Akun(Serializable):
    """Induk abstrak semua akun. Subclass wajib menentukan paket mana yang boleh diakses."""

    KOLOM = ["username", "hash_sandi", "peran", "nama", "telepon", "alamat"]
    PERAN = ""

    def __init__(self, username, hash_sandi, nama):
        self.__username = wajib_isi(username, "Username")
        self.__hash_sandi = wajib_isi(hash_sandi, "Hash kata sandi")
        self._nama = wajib_isi(nama, "Nama")

    @property
    def username(self):
        return self.__username

    @property
    def nama(self):
        return self._nama

    def cocokkan_sandi(self, sandi) -> bool:
        return hash_sandi(sandi) == self.__hash_sandi

    @abstractmethod
    def boleh_akses(self, paket) -> bool:
        """True jika akun ini boleh melihat paket tersebut."""

    def ke_baris(self) -> dict:
        return {"username": self.__username, "hash_sandi": self.__hash_sandi, "peran": self.PERAN,
                "nama": self._nama, "telepon": "", "alamat": ""}


class Admin(Akun):
    """Pengelola: memproses dan memantau semua paket."""

    PERAN = "admin"

    def boleh_akses(self, paket) -> bool:
        return True


class Pengirim(Akun):
    """Pelanggan yang mengirim paket. Kontaknya dipakai sebagai data pengirim paket."""

    PERAN = "pengirim"

    def __init__(self, username, hash_sandi, kontak):
        super().__init__(username, hash_sandi, kontak.nama)
        self.__kontak = kontak

    @property
    def kontak(self):
        return self.__kontak

    def boleh_akses(self, paket) -> bool:
        return paket.pemilik == self.username

    def ke_baris(self) -> dict:
        baris = super().ke_baris()
        baris["telepon"] = self.__kontak.telepon
        baris["alamat"] = self.__kontak.alamat
        return baris
