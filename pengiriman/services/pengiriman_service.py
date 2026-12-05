from datetime import datetime

from pengiriman.exceptions import ValidasiError
from pengiriman.layanan.jenis import buat_layanan, semua_layanan
from pengiriman.models.kontak import Kontak
from pengiriman.models.paket import Paket, cek_berat, cek_nilai_barang
from pengiriman.models.status import RiwayatStatus


class PengirimanService:
    def __init__(self, paket_repo, riwayat_repo):
        self._paket_repo = paket_repo
        self._riwayat_repo = riwayat_repo

    def cek_ongkir(self, berat_kg, nilai_barang) -> list:
        cek_berat(berat_kg)
        cek_nilai_barang(nilai_barang)
        hasil = []
        for layanan in semua_layanan():
            try:
                hasil.append((layanan, layanan.hitung_biaya(berat_kg, nilai_barang)))
            except ValidasiError:
                hasil.append((layanan, None))
        return hasil

    def buat_pengiriman(self, pengirim, penerima, deskripsi, berat_kg, nilai_barang, kode_layanan):
        layanan = buat_layanan(kode_layanan)
        waktu = datetime.now()
        paket = Paket(self._resi_berikutnya(), pengirim.username, pengirim.kontak, Kontak(*penerima),
                      deskripsi, berat_kg, nilai_barang, layanan.KODE, waktu)
        paket.tetapkan_biaya(layanan.hitung_biaya(paket.berat_kg, paket.nilai_barang))
        self._paket_repo.simpan(paket)
        self._riwayat_repo.tambah(RiwayatStatus(paket.resi, paket.status, waktu, ""))
        return paket, layanan.estimasi()

    def _resi_berikutnya(self) -> str:
        terakhir = 0
        for paket in self._paket_repo.muat_semua():
            terakhir = max(terakhir, int(paket.resi[3:]))
        return f"PKT{terakhir + 1:04d}"
