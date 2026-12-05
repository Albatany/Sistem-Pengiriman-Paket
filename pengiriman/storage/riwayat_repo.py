from datetime import datetime

from pengiriman.models.status import RiwayatStatus
from pengiriman.storage.csv_repo import CsvRepository


class RiwayatRepository(CsvRepository):
    def __init__(self, jalur):
        super().__init__(jalur, RiwayatStatus.KOLOM)

    def _dari_baris(self, baris):
        return RiwayatStatus(baris["resi"], baris["status"], datetime.fromisoformat(baris["waktu"]),
                             baris["keterangan"])

    def tambah(self, riwayat):
        self.simpan_semua(self.muat_semua() + [riwayat])

    def untuk_resi(self, resi) -> list:
        return [r for r in self.muat_semua() if r.resi == resi]
