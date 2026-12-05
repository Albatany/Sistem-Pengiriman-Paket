class LaporanService:
    def __init__(self, paket_repo):
        self._paket_repo = paket_repo

    def rekap(self, berdasarkan) -> list:
        jumlah = {}
        total = {}
        for paket in self._paket_repo.muat_semua():
            label = paket.status if berdasarkan == "status" else paket.kode_layanan
            jumlah[label] = jumlah.get(label, 0) + 1
            total[label] = total.get(label, 0) + paket.biaya
        return [(label, jumlah[label], total[label]) for label in sorted(jumlah)]

    def total(self):
        semua = self._paket_repo.muat_semua()
        total_biaya = 0
        for paket in semua:
            total_biaya += paket.biaya
        return len(semua), total_biaya
