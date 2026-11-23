"""Daftar layanan yang tersedia. Layanan baru cukup ditambahkan ke _JENIS."""
from pengiriman.exceptions import ValidasiError
from pengiriman.layanan.dasar import Layanan
from pengiriman.layanan.jenis import LayananExpress, LayananReguler, LayananSameDay

# Open/closed: jenis baru = satu class di jenis.py + satu nama di tuple ini, service dan CLI tidak berubah.
_JENIS = {kelas.KODE: kelas for kelas in (LayananReguler, LayananExpress, LayananSameDay)}


def buat_layanan(kode) -> Layanan:
    """Buat objek layanan dari kodenya. Huruf kecil dan spasi di tepi diabaikan."""
    kelas = _JENIS.get(kode.strip().upper())
    if kelas is None:
        raise ValidasiError(f"Kode layanan '{kode}' tidak terdaftar. Pilihan: {', '.join(_JENIS)}.")
    return kelas()


def daftar_layanan() -> list:
    """Satu objek untuk setiap layanan yang terdaftar."""
    return [kelas() for kelas in _JENIS.values()]
