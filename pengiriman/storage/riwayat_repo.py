"""Penyimpanan riwayat status di riwayat_status.csv."""
from datetime import datetime

from pengiriman.models.status import RiwayatStatus
from pengiriman.storage.csv_repo import CsvRepository


class RiwayatRepository(CsvRepository):
    """Satu baris riwayat_status.csv = satu objek RiwayatStatus. Satu paket bisa punya banyak baris."""

    def __init__(self, jalur):
        super().__init__(jalur, RiwayatStatus.KOLOM)

    def _dari_baris(self, baris):
        return RiwayatStatus(baris["resi"], baris["status"], datetime.fromisoformat(baris["waktu"]),
                             baris["keterangan"])

    def tambah(self, riwayat):
        """Tambahkan satu baris riwayat di akhir berkas."""
        # shortcut: menulis ulang seluruh berkas setiap tambah; ganti ke mode append jika riwayat sudah puluhan ribu baris.
        self.simpan_semua(self.muat_semua() + [riwayat])

    def untuk_resi(self, resi) -> list:
        """Semua riwayat satu paket, urut seperti di berkas (paling lama lebih dulu)."""
        return [r for r in self.muat_semua() if r.resi == resi]
