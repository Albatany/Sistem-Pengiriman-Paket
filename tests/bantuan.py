from datetime import datetime

from pengiriman.models.akun import Admin, Pengirim, hash_sandi
from pengiriman.models.kontak import Kontak
from pengiriman.models.paket import Paket

WAKTU = datetime(2026, 12, 1, 9, 0)
PENERIMA = ("Budi Santoso", "081234560002", "Jl. Melati 2, Kota Contoh")


def buat_pengirim(username="ani"):
    return Pengirim(username, hash_sandi("rahasia1"), Kontak("Ani Lestari", "081234560001", "Jl. Mawar 1"))


def buat_admin():
    return Admin("admin", hash_sandi("admin123"), "Admin Gudang")


def buat_paket(resi="PKT0001", pemilik="ani", berat=4.2, nilai=150000):
    pengirim = Kontak("Ani Lestari", "081234560001", "Jl. Mawar 1")
    penerima = Kontak(*PENERIMA)
    return Paket(resi, pemilik, pengirim, penerima, "Buku", berat, nilai, "REG", WAKTU)
