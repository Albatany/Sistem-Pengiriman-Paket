"""Tiga jenis layanan konkret dan daftar layanan yang tersedia."""
from pengiriman.exceptions import ValidasiError
from pengiriman.layanan.dasar import AsuransiMixin, Layanan


class LayananReguler(Layanan):
    """Paling murah dan paling lama, tanpa biaya tambahan."""

    KODE = "REG"
    NAMA = "Reguler"
    TARIF_DASAR = 8000
    TARIF_PER_KG = 3000
    BERAT_MAKS = 30

    def estimasi(self) -> str:
        return "3 sampai 5 hari"


class LayananExpress(AsuransiMixin, Layanan):
    """Lebih cepat, ditambah asuransi. AsuransiMixin ditaruh di kiri supaya dicari lebih dulu."""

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

    def biaya_tambahan(self, nilai_barang) -> int:
        # super() mengambil asuransi dari AsuransiMixin, lalu ditambah biaya prioritas
        return super().biaya_tambahan(nilai_barang) + self.BIAYA_PRIORITAS

    def estimasi(self) -> str:
        return "hari yang sama"


# Layanan baru cukup satu class di atas dan satu baris di sini; service dan menu tidak perlu diubah.
DAFTAR_LAYANAN = {"REG": LayananReguler, "EXP": LayananExpress, "SDY": LayananSameDay}


def buat_layanan(kode) -> Layanan:
    """Buat objek layanan dari kodenya. Huruf kecil dan spasi di tepi diabaikan."""
    kelas = DAFTAR_LAYANAN.get(kode.strip().upper())
    if kelas is None:
        raise ValidasiError(f"Kode layanan '{kode.strip()}' tidak terdaftar. Pilihan: {', '.join(DAFTAR_LAYANAN)}.")
    return kelas()


def semua_layanan() -> list:
    """Satu objek untuk setiap layanan yang terdaftar."""
    return [kelas() for kelas in DAFTAR_LAYANAN.values()]
