import math
from abc import ABC, abstractmethod

from pengiriman.exceptions import ValidasiError


class Layanan(ABC):
    KODE = ""
    NAMA = ""
    TARIF_DASAR = 0
    TARIF_PER_KG = 0
    BERAT_MAKS = 0

    def hitung_biaya(self, berat_kg, nilai_barang) -> int:
        if berat_kg > self.BERAT_MAKS:
            raise ValidasiError(f"Berat {berat_kg} kg melebihi batas layanan {self.NAMA} ({self.BERAT_MAKS} kg).")
        berat_tagihan = math.ceil(berat_kg)
        return self.TARIF_DASAR + berat_tagihan * self.TARIF_PER_KG + self.biaya_tambahan(nilai_barang)

    def biaya_tambahan(self, nilai_barang) -> int:
        return 0

    @abstractmethod
    def estimasi(self) -> str:
        pass


class AsuransiMixin:
    def biaya_tambahan(self, nilai_barang) -> int:
        # * 5 // 1000 = 0,5% tanpa pecahan, supaya biaya selalu rupiah bulat
        return super().biaya_tambahan(nilai_barang) + nilai_barang * 5 // 1000
