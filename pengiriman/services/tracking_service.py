"""Proses bisnis 2 dan 3: memperbarui status dan melacak paket."""
from datetime import datetime


class TrackingService:
    """Mengatur perubahan status dan pelacakan. Aturan transisi tetap dijaga oleh Paket."""

    def __init__(self, paket_repo, riwayat_repo, jam=datetime.now):
        self._paket_repo = paket_repo
        self._riwayat_repo = riwayat_repo
        self._jam = jam

    def perbarui_status(self, resi, status_baru, keterangan):
        """Ubah status paket, simpan paket, lalu tambah satu baris riwayat."""
        paket = self._paket_repo.cari(resi)
        riwayat = paket.ubah_status(status_baru, keterangan, self._jam())   # TransisiStatusError jika tidak sah
        self._paket_repo.simpan(paket)
        # shortcut: dua CSV ditulis berurutan, tidak atomik (sama seperti PengirimanService).
        self._riwayat_repo.tambah(riwayat)
        return riwayat

    def lacak(self, resi):
        """Data paket dan seluruh riwayatnya, gabungan paket.csv dan riwayat_status.csv."""
        paket = self._paket_repo.cari(resi)
        return paket, self._riwayat_repo.untuk_resi(paket.resi)

    def semua_paket(self) -> list:
        return self._paket_repo.muat_semua()
