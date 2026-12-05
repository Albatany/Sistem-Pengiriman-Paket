from getpass import getpass

from pengiriman.exceptions import ValidasiError
from pengiriman.models.kontak import wajib_isi
from pengiriman.models.paket import cek_berat, cek_nilai_barang
from pengiriman.ui.tampilan import pesan_gagal

LEBAR_LABEL = 22


def tanya(label):
    return input(f"  {label:<{LEBAR_LABEL}}: ")


def tanya_sandi(label):
    return getpass(f"  {label:<{LEBAR_LABEL}}: ")


def tanya_wajib(label):
    while True:
        try:
            return wajib_isi(tanya(label), label)
        except ValidasiError as e:
            pesan_gagal(f"{e} Coba lagi.")


def tanya_sampai_valid(label, periksa):
    while True:
        jawaban = tanya(label)
        try:
            return periksa(jawaban)
        except ValidasiError as e:
            pesan_gagal(f"{e} Coba lagi.")
        except ValueError:
            pesan_gagal(f"'{jawaban.strip()}' bukan angka yang benar. Coba lagi.")


def tanya_nomor(label, jumlah):
    while True:
        nomor = tanya_sampai_valid(label, angka_bulat)
        if 1 <= nomor <= jumlah:
            return nomor
        pesan_gagal(f"Pilih nomor 1 sampai {jumlah}.")


def angka_desimal(teks):
    return float(teks.strip().replace(",", "."))


def angka_bulat(teks):
    return int(teks.strip().replace(".", ""))


def baca_berat(teks):
    return cek_berat(angka_desimal(teks))


def baca_nilai_barang(teks):
    return cek_nilai_barang(angka_bulat(teks))
