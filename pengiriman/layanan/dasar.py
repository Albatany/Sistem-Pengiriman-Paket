"""Kerangka layanan: rumus biaya bersama (template method) dan mixin asuransi."""
import math
from abc import ABC, abstractmethod

from pengiriman.exceptions import ValidasiError
from pengiriman.utils import rupiah


# [MATERI] 9. Abstract class and interface: Layanan punya method abstrak estimasi(), jadi tidak bisa dibuat langsung.
class Layanan(ABC):
    """Induk semua jenis layanan. Subclass mengganti angka tarif dan mengisi estimasi()."""

    KODE = ""
    NAMA = ""
    TARIF_DASAR = 0
    TARIF_PER_KG = 0
    BERAT_MAKS = 0

    # [MATERI] 10. Template method and exception handling: urutan hitung tetap di sini, langkah biaya_tambahan diisi subclass.
    def hitung_biaya(self, paket) -> int:
        """Biaya = tarif dasar + (berat dibulatkan ke atas) x tarif per kg + biaya tambahan."""
        if paket.berat_kg > self.BERAT_MAKS:
            raise ValidasiError(
                f"Berat {paket.berat_kg} kg melebihi batas layanan {self.NAMA} ({self.BERAT_MAKS} kg).")
        berat_tagihan = math.ceil(paket.berat_kg)
        return self.TARIF_DASAR + berat_tagihan * self.TARIF_PER_KG + self.biaya_tambahan(paket)

    def biaya_tambahan(self, paket) -> int:
        """Langkah yang boleh diganti subclass. Bawaan: tanpa biaya tambahan."""
        return 0

    @abstractmethod
    def estimasi(self) -> str:
        """Perkiraan lama pengiriman, wajib diisi setiap jenis layanan."""

    def ringkasan(self) -> str:
        return (f"{self.KODE}  {self.NAMA:<9} {rupiah(self.TARIF_DASAR)} + {rupiah(self.TARIF_PER_KG)}/kg, "
                f"maks {self.BERAT_MAKS} kg, {self.estimasi()}")


# [MATERI] 3. Multiple inheritance: mixin kecil yang hanya menambah asuransi, digabung dengan Layanan di LayananExpress.
class AsuransiMixin:
    """Menambah asuransi 0,5% dari nilai barang ke biaya tambahan."""

    def biaya_tambahan(self, paket) -> int:
        # * 5 // 1000 = 0,5% tanpa float, supaya hasilnya selalu rupiah bulat
        return super().biaya_tambahan(paket) + paket.nilai_barang * 5 // 1000
