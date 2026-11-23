"""Hirarki exception aplikasi. CLI cukup menangkap PengirimanError untuk semua kesalahan."""


# [MATERI] 2. Inheritance and class hierarchy: empat error khusus turun dari satu induk PengirimanError.
# [MATERI] 10. Template method and exception handling: hirarki exception sendiri, ditangkap sekali di AplikasiCLI.jalankan.
class PengirimanError(Exception):
    """Induk semua kesalahan yang pesannya boleh ditampilkan ke pengguna."""


class ValidasiError(PengirimanError):
    """Data masukan melanggar aturan bisnis (kosong, format salah, berat berlebih)."""


class PaketTidakDitemukanError(PengirimanError):
    """Resi yang dicari tidak ada di paket.csv."""


class TransisiStatusError(PengirimanError):
    """Perubahan status tidak mengikuti urutan yang sah."""


class PenyimpananError(PengirimanError):
    """Berkas CSV tidak bisa dibaca atau ditulis."""
