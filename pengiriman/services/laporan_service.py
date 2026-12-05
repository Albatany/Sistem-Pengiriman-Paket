"""Proses bisnis 4: rekap jumlah paket dan total biaya untuk admin."""


class LaporanService:
    """Membuat rekap dari seluruh paket. Hanya membaca, tidak pernah menulis berkas."""

    def __init__(self, paket_repo):
        self._paket_repo = paket_repo

    def rekap(self, berdasarkan) -> list:
        """Daftar (label, jumlah paket, total biaya) per "status" atau per "layanan", urut menurut label."""
        jumlah = {}
        total = {}
        for paket in self._paket_repo.muat_semua():
            label = paket.status if berdasarkan == "status" else paket.kode_layanan
            jumlah[label] = jumlah.get(label, 0) + 1
            total[label] = total.get(label, 0) + paket.biaya
        return [(label, jumlah[label], total[label]) for label in sorted(jumlah)]

    def total(self):
        """(jumlah semua paket, total semua biaya)."""
        semua = self._paket_repo.muat_semua()
        total_biaya = 0
        for paket in semua:
            total_biaya += paket.biaya
        return len(semua), total_biaya
