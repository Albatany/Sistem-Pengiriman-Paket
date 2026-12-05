from datetime import datetime

from pengiriman.exceptions import PaketTidakDitemukanError
from pengiriman.models.kontak import Kontak
from pengiriman.models.paket import Paket
from pengiriman.storage.csv_repo import CsvRepository


class PaketRepository(CsvRepository):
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
        resi = resi.strip().upper()
        for paket in self.muat_semua():
            if paket.resi == resi:
                return paket
        raise PaketTidakDitemukanError(f"Paket dengan resi '{resi}' tidak ditemukan.")

    def simpan(self, paket):
        semua = self.muat_semua()
        daftar_resi = [p.resi for p in semua]
        if paket.resi in daftar_resi:
            semua[daftar_resi.index(paket.resi)] = paket
        else:
            semua.append(paket)
        self.simpan_semua(semua)
