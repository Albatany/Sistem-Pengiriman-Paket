"""Penyimpanan paket di paket.csv."""
from pengiriman.exceptions import PaketTidakDitemukanError
from pengiriman.models.paket import Paket
from pengiriman.storage.csv_repo import CsvRepository


class PaketRepository(CsvRepository):
    """Satu baris paket.csv = satu objek Paket."""

    def __init__(self, jalur):
        super().__init__(jalur, Paket.KOLOM)

    def _dari_baris(self, baris):
        return Paket.dari_baris(baris)

    def cari(self, resi) -> Paket:
        """Paket dengan resi ini. Huruf kecil dan spasi di tepi diabaikan."""
        resi = resi.strip().upper()
        # shortcut: membaca seluruh berkas setiap pencarian, cukup untuk ribuan paket; pakai database jika data jauh lebih besar.
        for paket in self.muat_semua():
            if paket.resi == resi:
                return paket
        raise PaketTidakDitemukanError(f"Paket dengan resi '{resi}' tidak ditemukan.")

    def simpan(self, paket):
        """Ganti paket yang resinya sama, atau tambahkan jika paket baru."""
        # != dan sorted() memakai __eq__ dan __lt__ milik Paket (keduanya berdasarkan resi)
        semua = [p for p in self.muat_semua() if p != paket]
        semua.append(paket)
        self.simpan_semua(sorted(semua))
