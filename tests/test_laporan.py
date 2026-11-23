import unittest
from datetime import datetime

from pengiriman.models.kontak import Kontak
from pengiriman.models.paket import Paket
from pengiriman.models.status import StatusPengiriman as S
from pengiriman.services.laporan_service import BarisRekap, LaporanService


# [MATERI] 5. Duck typing: repo palsu bukan turunan CsvRepository, cukup punya muat_semua() dan LaporanService menerimanya.
class RepoPalsu:
    def __init__(self, daftar):
        self.daftar = daftar

    def muat_semua(self):
        return self.daftar


def paket(resi, kode, biaya, status=S.DITERIMA):
    kontak = Kontak("Ani", "081234560001", "Jl. Mawar 1")
    return Paket(resi, kontak, kontak, "Buku", 1.0, 0, kode, datetime(2026, 11, 20), biaya, status)


class TestLaporan(unittest.TestCase):
    def setUp(self):
        self.laporan = LaporanService(RepoPalsu([
            paket("PKT0001", "REG", 23000, S.TERKIRIM),
            paket("PKT0002", "EXP", 32000),
            paket("PKT0003", "REG", 11000),
        ]))

    def test_rekap_per_status(self):
        hasil = [(b.label, b.jumlah, b.total_biaya) for b in self.laporan.rekap_per_status()]
        self.assertEqual(hasil, [("DITERIMA", 2, 43000), ("TERKIRIM", 1, 23000)])

    def test_rekap_per_layanan_memakai_kode(self):
        hasil = [(b.label, b.jumlah, b.total_biaya) for b in self.laporan.rekap_per_layanan()]
        self.assertEqual(hasil, [("EXP", 1, 32000), ("REG", 2, 34000)])

    def test_kedua_rekap_konsisten(self):
        for rekap in (self.laporan.rekap_per_status(), self.laporan.rekap_per_layanan()):
            self.assertEqual(sum(b.jumlah for b in rekap), 3)
            self.assertEqual(sum(b.total_biaya for b in rekap), 66000)

    def test_repo_kosong(self):
        self.assertEqual(LaporanService(RepoPalsu([])).rekap_per_status(), [])

    def test_ringkasan_baris_rekap(self):
        self.assertEqual(BarisRekap("REG", 2, 34000).ringkasan(), "REG                  2 paket     Rp 34.000")


if __name__ == "__main__":
    unittest.main()
