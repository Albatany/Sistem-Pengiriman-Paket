"""Jenis layanan pengiriman dan cara menghitung biayanya."""
import math
from abc import ABC, abstractmethod

from model import ValidasiError, rupiah


# [MATERI] Abstract Class and Interface: Layanan punya method abstrak estimasi(), jadi tidak bisa dibuat langsung.
class Layanan(ABC):
    """Induk semua jenis layanan. Subclass mengganti angka tarif dan mengisi estimasi()."""

    KODE = ""
    NAMA = ""
    TARIF_DASAR = 0
    TARIF_PER_KG = 0
    BERAT_MAKS = 0

    # [MATERI] Template Method and Exception Handling: urutan hitung tetap di sini, langkah biaya_tambahan diisi subclass.
    def hitung_biaya(self, paket):
        """Biaya = tarif dasar + (berat dibulatkan ke atas) x tarif per kg + biaya tambahan."""
        if paket.berat_kg > self.BERAT_MAKS:
            raise ValidasiError(f"Berat {paket.berat_kg} kg melebihi batas layanan {self.NAMA} ({self.BERAT_MAKS} kg).")
        berat_tagihan = math.ceil(paket.berat_kg)
        return self.TARIF_DASAR + berat_tagihan * self.TARIF_PER_KG + self.biaya_tambahan(paket)

    def biaya_tambahan(self, paket):
        """Langkah yang boleh diganti subclass. Bawaan: tanpa biaya tambahan."""
        return 0

    @abstractmethod
    def estimasi(self):
        """Perkiraan lama pengiriman, wajib diisi setiap jenis layanan."""

    def ringkasan(self):
        return (f"{self.KODE}  {self.NAMA:<9} {rupiah(self.TARIF_DASAR)} + {rupiah(self.TARIF_PER_KG)}/kg, "
                f"maks {self.BERAT_MAKS} kg, {self.estimasi()}")


class AsuransiMixin:
    """Menambah asuransi 0,5% dari nilai barang ke biaya tambahan."""

    def biaya_tambahan(self, paket):
        # * 5 // 1000 = 0,5% tanpa pecahan, jadi biaya selalu rupiah bulat
        return super().biaya_tambahan(paket) + paket.nilai_barang * 5 // 1000


# [MATERI] Inheritance and Hierarchy Class: Layanan, lalu LayananExpress, lalu LayananSameDay (tiga tingkat).
class LayananReguler(Layanan):
    """Paling murah dan paling lama, tanpa biaya tambahan."""

    KODE = "REG"
    NAMA = "Reguler"
    TARIF_DASAR = 8000
    TARIF_PER_KG = 3000
    BERAT_MAKS = 30

    def estimasi(self):
        return "3 sampai 5 hari"


# [MATERI] Multiple Inheritance: AsuransiMixin di kiri supaya biaya_tambahan miliknya dicari lebih dulu.
class LayananExpress(AsuransiMixin, Layanan):
    """Lebih cepat, ditambah asuransi dari AsuransiMixin."""

    KODE = "EXP"
    NAMA = "Express"
    TARIF_DASAR = 15000
    TARIF_PER_KG = 5000
    BERAT_MAKS = 20

    def estimasi(self):
        return "1 sampai 2 hari"


class LayananSameDay(LayananExpress):
    """Sampai hari itu juga: asuransi seperti Express ditambah biaya prioritas."""

    KODE = "SDY"
    NAMA = "Same Day"
    TARIF_DASAR = 25000
    TARIF_PER_KG = 8000
    BERAT_MAKS = 5
    BIAYA_PRIORITAS = 10000

    # [MATERI] Polimorfisme: override memakai super() untuk mengambil asuransi lalu menambah biaya prioritas.
    def biaya_tambahan(self, paket):
        return super().biaya_tambahan(paket) + self.BIAYA_PRIORITAS

    def estimasi(self):
        return "hari yang sama"


# Layanan baru cukup ditambahkan satu baris di sini; sistem dan menu tidak perlu diubah.
DAFTAR_LAYANAN = {"REG": LayananReguler, "EXP": LayananExpress, "SDY": LayananSameDay}


def buat_layanan(kode):
    """Buat objek layanan dari kodenya. Huruf kecil dan spasi di tepi diabaikan."""
    kelas = DAFTAR_LAYANAN.get(kode.strip().upper())
    if kelas is None:
        raise ValidasiError(f"Kode layanan '{kode}' tidak terdaftar. Pilihan: {', '.join(DAFTAR_LAYANAN)}.")
    return kelas()
