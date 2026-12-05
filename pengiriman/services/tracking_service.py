from datetime import datetime

from pengiriman.exceptions import PaketTidakDitemukanError


class TrackingService:
    def __init__(self, paket_repo, riwayat_repo):
        self._paket_repo = paket_repo
        self._riwayat_repo = riwayat_repo

    def daftar_paket(self, akun) -> list:
        return [paket for paket in self._paket_repo.muat_semua() if akun.boleh_akses(paket)]

    def lacak(self, resi, akun):
        paket = self._paket_repo.cari(resi)
        if not akun.boleh_akses(paket):
            raise PaketTidakDitemukanError(f"Paket dengan resi '{paket.resi}' tidak ditemukan.")
        return paket, self._riwayat_repo.untuk_resi(paket.resi)

    def perbarui_status(self, resi, status_baru, keterangan):
        paket = self._paket_repo.cari(resi)
        riwayat = paket.ubah_status(status_baru, keterangan, datetime.now())
        self._paket_repo.simpan(paket)
        self._riwayat_repo.tambah(riwayat)
        return riwayat
