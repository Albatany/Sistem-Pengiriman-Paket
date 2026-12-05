"""Semua jenis kesalahan aplikasi. Menu cukup menangkap PengirimanError untuk menampilkan pesannya."""


class PengirimanError(Exception):
    """Induk semua kesalahan yang pesannya boleh ditampilkan ke pengguna."""


class ValidasiError(PengirimanError):
    """Data masukan melanggar aturan (kosong, format salah, berat berlebih)."""


class PaketTidakDitemukanError(PengirimanError):
    """Resi tidak ada, atau paketnya bukan milik pengirim yang sedang masuk."""


class TransisiStatusError(PengirimanError):
    """Perubahan status tidak mengikuti urutan yang sah."""


class PenyimpananError(PengirimanError):
    """Berkas CSV tidak bisa dibaca atau ditulis."""


class LoginGagalError(PengirimanError):
    """Username atau kata sandi salah."""
