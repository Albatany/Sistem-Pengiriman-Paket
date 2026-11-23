"""Kontak pengirim atau penerima, beserta fungsi validasi teks yang dipakai ulang oleh Paket."""
from pengiriman.exceptions import ValidasiError


def wajib_isi(teks, nama_isian) -> str:
    """Kembalikan teks tanpa spasi di tepi. Tolak jika kosong."""
    teks = (teks or "").strip()
    if not teks:
        raise ValidasiError(f"{nama_isian} tidak boleh kosong.")
    return teks


def cek_telepon(teks) -> str:
    """Telepon harus 8 sampai 15 digit angka, boleh diawali tanda +."""
    teks = (teks or "").strip()
    angka = teks[1:] if teks.startswith("+") else teks
    # isascii() menolak digit non-latin yang tetap lolos isdigit()
    if not (angka.isascii() and angka.isdigit() and 8 <= len(angka) <= 15):
        raise ValidasiError(f"Telepon '{teks}' harus 8 sampai 15 digit angka (boleh diawali +).")
    return teks


# [MATERI] 1. Class definition and object creation: __init__ hanya menghasilkan objek Kontak yang sudah valid.
# [MATERI] 7. Encapsulation: atribut terlindung _nama, _telepon, _alamat hanya dibaca lewat property.
class Kontak:
    """Nama, telepon, dan alamat satu orang. Tidak bisa diubah setelah dibuat."""

    def __init__(self, nama, telepon, alamat):
        self._nama = wajib_isi(nama, "Nama")
        self._telepon = cek_telepon(telepon)
        self._alamat = wajib_isi(alamat, "Alamat")

    @property
    def nama(self):
        return self._nama

    @property
    def telepon(self):
        return self._telepon

    @property
    def alamat(self):
        return self._alamat

    def __str__(self):
        return f"{self._nama} ({self._telepon}), {self._alamat}"
