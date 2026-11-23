import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from pengiriman.exceptions import (PaketTidakDitemukanError, PenyimpananError,
                                   TransisiStatusError, ValidasiError)
from pengiriman.models.status import StatusPengiriman as S
from pengiriman.services.pengiriman_service import PengirimanService
from pengiriman.services.tracking_service import TrackingService
from pengiriman.storage.paket_repo import PaketRepository
from pengiriman.storage.riwayat_repo import RiwayatRepository
from pengiriman.ui.cli import tanya_telepon

PENGIRIM = ("Ani", "081234560001", "Jl. Mawar 1, Kota Contoh")
PENERIMA = ("Budi", "081234560002", "Jl. Melati 2, Kota Contoh")


def jam_palsu(*waktu):
    """Setiap pemanggilan mengembalikan waktu berikutnya dari daftar, supaya tes tidak bergantung jam nyata."""
    return iter(waktu).__next__


class TestAlurDenganCsv(unittest.TestCase):
    """Semua berkas ditulis ke folder sementara, folder data/ tidak disentuh."""

    def setUp(self):
        self._folder = tempfile.TemporaryDirectory()
        self.folder = Path(self._folder.name)
        self.berkas_paket = self.folder / "paket.csv"
        self.berkas_riwayat = self.folder / "riwayat_status.csv"

    def tearDown(self):
        self._folder.cleanup()

    def rakit(self, *waktu):
        """Buat objek baru dari berkas yang sama, seperti aplikasi dibuka ulang."""
        paket_repo = PaketRepository(self.berkas_paket)
        riwayat_repo = RiwayatRepository(self.berkas_riwayat)
        jam = jam_palsu(*waktu)
        return PengirimanService(paket_repo, riwayat_repo, jam), TrackingService(paket_repo, riwayat_repo, jam)

    def baris(self, berkas):
        return berkas.read_text(encoding="utf-8").splitlines()

    def test_berkas_baru_dibuat_dengan_header(self):
        self.rakit()
        self.assertEqual(self.baris(self.berkas_paket)[0].split(",")[0], "resi")
        self.assertEqual(self.baris(self.berkas_riwayat), ["resi,waktu,status,keterangan"])

    def test_alur_penuh_dan_data_bertahan_setelah_dibuka_ulang(self):
        pengiriman, tracking = self.rakit(datetime(2026, 11, 20, 9, 0), datetime(2026, 11, 20, 13, 0))
        paket, estimasi = pengiriman.buat_pengiriman(PENGIRIM, PENERIMA, "Buku", 4.2, 150000, "reg")
        self.assertEqual((paket.resi, paket.biaya, estimasi), ("PKT0001", 23000, "3 sampai 5 hari"))
        self.assertEqual(len(self.baris(self.berkas_paket)), 2)
        self.assertEqual(self.baris(self.berkas_riwayat)[1],
                         "PKT0001,2026-11-20T09:00:00,DITERIMA,Paket diterima di gudang asal")

        tracking.perbarui_status("pkt0001", S.DALAM_PERJALANAN, "Berangkat")
        self.assertIn(",DALAM_PERJALANAN,2026-11-20T09:00:00,2026-11-20T13:00:00", self.baris(self.berkas_paket)[1])

        pengiriman, tracking = self.rakit(datetime(2026, 11, 20, 15, 0))   # "restart"
        paket, riwayat = tracking.lacak("PKT0001")
        self.assertEqual(paket.status, S.DALAM_PERJALANAN)
        self.assertEqual([r.status for r in riwayat], [S.DITERIMA, S.DALAM_PERJALANAN])
        kedua, _ = pengiriman.buat_pengiriman(PENGIRIM, PENERIMA, "Sepatu", 2.3, 400000, "EXP")
        self.assertEqual((kedua.resi, kedua.biaya), ("PKT0002", 32000))

    def test_resi_lanjut_walau_beda_hari(self):
        pengiriman, _ = self.rakit(datetime(2026, 11, 20, 9, 0), datetime(2026, 11, 21, 9, 0))
        pengiriman.buat_pengiriman(PENGIRIM, PENERIMA, "Buku", 1, 0, "REG")
        paket, _ = pengiriman.buat_pengiriman(PENGIRIM, PENERIMA, "Buku", 1, 0, "REG")
        self.assertEqual(paket.resi, "PKT0002")

    def test_transisi_tidak_sah_tidak_mengubah_berkas(self):
        pengiriman, tracking = self.rakit(datetime(2026, 11, 20, 9, 0), datetime(2026, 11, 20, 10, 0))
        pengiriman.buat_pengiriman(PENGIRIM, PENERIMA, "Buku", 1, 0, "REG")
        sebelum = (self.baris(self.berkas_paket), self.baris(self.berkas_riwayat))
        with self.assertRaises(TransisiStatusError):
            tracking.perbarui_status("PKT0001", S.TERKIRIM, "")
        self.assertEqual((self.baris(self.berkas_paket), self.baris(self.berkas_riwayat)), sebelum)

    def test_input_tidak_valid_tidak_menyimpan_apa_pun(self):
        pengiriman, tracking = self.rakit(datetime(2026, 11, 20, 9, 0))
        with self.assertRaises(ValidasiError):
            pengiriman.buat_pengiriman(PENGIRIM, PENERIMA, "Lemari", 6, 0, "SDY")   # batas Same Day 5 kg
        with self.assertRaises(ValidasiError):
            pengiriman.buat_pengiriman(PENGIRIM, PENERIMA, "Buku", 1, 0, "XYZ")
        self.assertEqual(len(self.baris(self.berkas_paket)), 1)
        with self.assertRaises(PaketTidakDitemukanError):
            tracking.lacak("PKT9999")

    def test_csv_rusak_memicu_penyimpanan_error(self):
        pengiriman, _ = self.rakit(datetime(2026, 11, 20, 9, 0))
        pengiriman.buat_pengiriman(PENGIRIM, PENERIMA, "Buku", 1, 0, "REG")
        with open(self.berkas_paket, "a", encoding="utf-8") as berkas:
            berkas.write("PKT0002,Ani,081234560001,Jl,Budi,081234560002,Jl,Buku,berat?,0,REG,0,DITERIMA,x,x\n")
        with self.assertRaises(PenyimpananError) as konteks:
            PaketRepository(self.berkas_paket).muat_semua()
        self.assertIn("paket.csv baris 3", str(konteks.exception))
        self.assertIsInstance(konteks.exception.__cause__, ValueError)   # raise ... from

    def test_tidak_ada_sisa_berkas_sementara(self):
        pengiriman, _ = self.rakit(datetime(2026, 11, 20, 9, 0))
        pengiriman.buat_pengiriman(PENGIRIM, PENERIMA, "Buku", 1, 0, "REG")
        self.assertEqual(sorted(p.name for p in self.folder.iterdir()), ["paket.csv", "riwayat_status.csv"])


class RepoMemori:
    """Repo palsu di memori: punya method yang dipakai service, tanpa berkas sama sekali."""

    def __init__(self):
        self.isi = []

    def muat_semua(self):
        return list(self.isi)

    def simpan(self, objek):
        self.isi.append(objek)

    def tambah(self, objek):
        self.isi.append(objek)


class TestServiceDenganRepoPalsu(unittest.TestCase):
    def test_service_tidak_bergantung_pada_csv(self):
        paket_repo, riwayat_repo = RepoMemori(), RepoMemori()
        service = PengirimanService(paket_repo, riwayat_repo, jam_palsu(datetime(2026, 11, 20, 9, 0)))
        paket, _ = service.buat_pengiriman(PENGIRIM, PENERIMA, "Buku", 1, 100000, "SDY")
        self.assertEqual((paket.biaya, len(paket_repo.isi), len(riwayat_repo.isi)), (43500, 1, 1))



class TestTanyaTelepon(unittest.TestCase):
    def test_huruf_ditolak_lalu_ditanya_ulang(self):
        # input() dan print() diganti tiruan supaya tes tidak menunggu ketikan
        with patch("builtins.input", side_effect=["nolsatu", "081234560001"]), patch("builtins.print") as cetak:
            self.assertEqual(tanya_telepon("pengirim"), "081234560001")
        self.assertIn("Coba lagi.", cetak.call_args.args[0])


if __name__ == "__main__":
    unittest.main()
