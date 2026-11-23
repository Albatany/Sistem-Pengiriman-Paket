"""Proses bisnis 4: rekap jumlah paket dan total biaya."""
from pengiriman.utils import rupiah


class BarisRekap:
    """Satu baris rekap: label (nama status atau kode layanan), jumlah paket, dan total biaya."""

    def __init__(self, label, jumlah, total_biaya):
        self.__label = label
        self.__jumlah = jumlah
        self.__total_biaya = total_biaya

    @property
    def label(self):
        return self.__label

    @property
    def jumlah(self):
        return self.__jumlah

    @property
    def total_biaya(self):
        return self.__total_biaya

    def ringkasan(self) -> str:
        return f"{self.__label:<18} {self.__jumlah:>3} paket  {rupiah(self.__total_biaya):>12}"


class LaporanService:
    """Membuat rekap dari repo apa pun yang punya muat_semua() (duck typing), jadi tidak meng-import storage."""

    def __init__(self, paket_repo):
        self._paket_repo = paket_repo

    def rekap_per_status(self) -> list:
        return self._rekap(lambda paket: paket.status.name)

    def rekap_per_layanan(self) -> list:
        return self._rekap(lambda paket: paket.kode_layanan)

    def _rekap(self, ambil_label) -> list:
        """Kelompokkan paket menurut label dari ambil_label(paket), lalu hitung jumlah dan total biaya."""
        jumlah, total = {}, {}
        for paket in self._paket_repo.muat_semua():
            label = ambil_label(paket)
            jumlah[label] = jumlah.get(label, 0) + 1
            total[label] = total.get(label, 0) + paket.biaya
        return [BarisRekap(label, jumlah[label], total[label]) for label in sorted(jumlah)]
