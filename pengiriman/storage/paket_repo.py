"""Penyimpanan paket di paket.csv."""
from datetime import datetime

from pengiriman.exceptions import PaketTidakDitemukanError
from pengiriman.models.kontak import Kontak
from pengiriman.models.paket import Paket
from pengiriman.storage.csv_repo import CsvRepository


class PaketRepository(CsvRepository):
    """Satu baris paket.csv = satu objek Paket."""

    def __init__(self, jalur):
        super().__init__(jalur, Paket.KOLOM)

    def _dari_baris(self, baris):
        pengirim = Kontak(baris["pengirim_nama"], baris["pengirim_telepon"], baris["pengirim_alamat"])
        penerima = Kontak(baris["penerima_nama"], baris["penerima_telepon"], baris["penerima_alamat"])
        return Paket(baris["resi"], baris["pemilik"], pengirim, penerima, baris["deskripsi"],
                     float(baris["berat_kg"]), int(baris["nilai_barang"]), baris["kode_layanan"],
                     datetime.fromisoformat(baris["dibuat_pada"]), int(baris["biaya"]), baris["status"],
                     datetime.fromisoformat(baris["diperbarui_pada"]))

    def cari(self, resi) -> Paket:
        """Paket dengan resi ini. Huruf kecil dan spasi di tepi diabaikan."""
        resi = resi.strip().upper()
        # shortcut: membaca seluruh berkas setiap pencarian, cukup untuk ribuan paket; pakai database jika data jauh lebih besar.
        for paket in self.muat_semua():
            if paket.resi == resi:
                return paket
        raise PaketTidakDitemukanError(f"Paket dengan resi '{resi}' tidak ditemukan.")

    def simpan(self, paket):
        """Ganti paket yang resinya sama di posisinya, atau tambahkan di akhir jika paket baru."""
        semua = self.muat_semua()
        daftar_resi = [p.resi for p in semua]
        if paket.resi in daftar_resi:
            semua[daftar_resi.index(paket.resi)] = paket
        else:
            semua.append(paket)
        self.simpan_semua(semua)
