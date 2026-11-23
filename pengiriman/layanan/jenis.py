"""Tiga jenis layanan konkret. Masing-masing mengganti tarif, batas berat, estimasi, dan biaya tambahan."""
from pengiriman.layanan.dasar import AsuransiMixin, Layanan


# [MATERI] 2. Inheritance and class hierarchy: Layanan, lalu LayananExpress, lalu LayananSameDay (tiga tingkat).
class LayananReguler(Layanan):
    """Paling murah dan paling lama, tanpa biaya tambahan."""

    KODE = "REG"
    NAMA = "Reguler"
    TARIF_DASAR = 8000
    TARIF_PER_KG = 3000
    BERAT_MAKS = 30

    def estimasi(self) -> str:
        return "3 sampai 5 hari"


# [MATERI] 3. Multiple inheritance: AsuransiMixin di kiri supaya biaya_tambahan miliknya dicari lebih dulu menurut MRO.
class LayananExpress(AsuransiMixin, Layanan):
    """Lebih cepat, ditambah asuransi dari AsuransiMixin."""

    KODE = "EXP"
    NAMA = "Express"
    TARIF_DASAR = 15000
    TARIF_PER_KG = 5000
    BERAT_MAKS = 20

    def estimasi(self) -> str:
        return "1 sampai 2 hari"


class LayananSameDay(LayananExpress):
    """Sampai hari itu juga: asuransi seperti Express ditambah biaya prioritas."""

    KODE = "SDY"
    NAMA = "Same Day"
    TARIF_DASAR = 25000
    TARIF_PER_KG = 8000
    BERAT_MAKS = 5
    BIAYA_PRIORITAS = 10000

    # [MATERI] 6. Polymorphism lanjutan: override memakai super() untuk mengambil asuransi, lalu menambah biaya prioritas.
    def biaya_tambahan(self, paket) -> int:
        return super().biaya_tambahan(paket) + self.BIAYA_PRIORITAS

    def estimasi(self) -> str:
        return "hari yang sama"
