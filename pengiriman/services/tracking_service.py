"""Proses bisnis 2 dan 3: memperbarui status dan melacak paket."""
from datetime import datetime

from pengiriman.exceptions import PaketTidakDitemukanError


class TrackingService:
    """Mengatur perubahan status dan pelacakan. Aturan transisi tetap dijaga oleh Paket."""

    def __init__(self, paket_repo, riwayat_repo):
        self._paket_repo = paket_repo
        self._riwayat_repo = riwayat_repo

    def daftar_paket(self, akun) -> list:
        """Semua paket untuk Admin, hanya paket miliknya untuk Pengirim."""
        return [paket for paket in self._paket_repo.muat_semua() if akun.boleh_akses(paket)]

    def lacak(self, resi, akun):
        """Data paket dan seluruh riwayatnya. Paket milik orang lain dianggap tidak ditemukan."""
        paket = self._paket_repo.cari(resi)
        if not akun.boleh_akses(paket):
            raise PaketTidakDitemukanError(f"Paket dengan resi '{paket.resi}' tidak ditemukan.")
        return paket, self._riwayat_repo.untuk_resi(paket.resi)

    def perbarui_status(self, resi, status_baru, keterangan):
        """Ubah status paket, simpan paket, lalu tambah satu baris riwayat. Hanya dipanggil dari menu admin."""
        paket = self._paket_repo.cari(resi)
        riwayat = paket.ubah_status(status_baru, keterangan, datetime.now())   # TransisiStatusError jika tidak sah
        self._paket_repo.simpan(paket)
        self._riwayat_repo.tambah(riwayat)
        return riwayat
