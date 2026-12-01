"""Tes program. Jalankan dari folder ini: python3 -m unittest -v"""
import shutil
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from layanan import (AsuransiMixin, Layanan, LayananExpress, LayananReguler, LayananSameDay,
                     buat_layanan)
from model import (LABEL_STATUS, TRANSISI_SAH, Kontak, Paket, PenyimpananError, TransisiStatusError, ValidasiError)
from penyimpanan import PaketCSV, RiwayatCSV
from sistem import SistemPengiriman

FOLDER_DATA = Path(__file__).resolve().parent / "data"

WAKTU = datetime(2026, 12, 1, 9, 0)


def buat_paket(resi="PKT0001", berat=4.2, nilai=150000):
    pengirim = Kontak("Ani Lestari", "081234560001", "Jl. Mawar 1")
    penerima = Kontak("Budi Santoso", "+6281234560002", "Jl. Melati 2")
    return Paket(resi, pengirim, penerima, "Buku", berat, nilai, "REG", WAKTU)


class TestModel(unittest.TestCase):
    def test_transisi_sah_mengembalikan_riwayat(self):
        paket = buat_paket()
        riwayat = paket.ubah_status("DALAM_PERJALANAN", "Berangkat", WAKTU)
        self.assertEqual(paket.status, "DALAM_PERJALANAN")
        self.assertEqual((riwayat.resi, riwayat.status, riwayat.keterangan), ("PKT0001", "DALAM_PERJALANAN", "Berangkat"))

    def test_transisi_tidak_sah_ditolak_status_tetap(self):
        paket = buat_paket()
        with self.assertRaises(TransisiStatusError) as hasil:
            paket.ubah_status("TERKIRIM", "", WAKTU)
        self.assertIn("DALAM_PERJALANAN", str(hasil.exception))
        self.assertEqual(paket.status, "DITERIMA")

    def test_status_tidak_punya_setter(self):
        with self.assertRaises(AttributeError):
            buat_paket().status = "TERKIRIM"

    def test_validasi_kontak(self):
        with self.assertRaises(ValidasiError):
            Kontak("", "081234560001", "Jl. Mawar 1")
        with self.assertRaises(ValidasiError):
            Kontak("Ani Lestari", "08abc", "Jl. Mawar 1")
        self.assertEqual(Kontak("Ani", "+6281200000203", "Jl. Mawar 1").telepon, "+6281200000203")

    def test_validasi_berat(self):
        for berat in (0, -1, float("nan"), float("inf")):
            with self.assertRaises(ValidasiError):
                buat_paket(berat=berat)

    def test_urutan_status_di_menu(self):
        # nomor status di menu perbarui status mengikuti urutan ini
        self.assertEqual(list(TRANSISI_SAH), ["DITERIMA", "DALAM_PERJALANAN", "DALAM_PENGANTARAN",
                                              "TERKIRIM", "GAGAL_KIRIM", "DIRETUR"])

    def test_ke_baris_urut_kolom(self):
        paket = buat_paket()
        self.assertEqual(list(paket.ke_baris()), Paket.KOLOM)
        riwayat = paket.ubah_status("DALAM_PERJALANAN", "", WAKTU)
        self.assertEqual(riwayat.ke_baris()["keterangan"], LABEL_STATUS["DALAM_PERJALANAN"])


class TestLayanan(unittest.TestCase):
    def test_tiga_contoh_biaya(self):
        self.assertEqual(LayananReguler().hitung_biaya(buat_paket(berat=4.2, nilai=0)), 23000)
        self.assertEqual(LayananExpress().hitung_biaya(buat_paket(berat=2.3, nilai=400000)), 32000)
        self.assertEqual(LayananSameDay().hitung_biaya(buat_paket(berat=1, nilai=100000)), 43500)

    def test_batas_berat(self):
        for layanan, batas in ((LayananReguler(), 30), (LayananExpress(), 20), (LayananSameDay(), 5)):
            layanan.hitung_biaya(buat_paket(berat=batas))
            with self.assertRaises(ValidasiError):
                layanan.hitung_biaya(buat_paket(berat=batas + 0.1))

    def test_mro_express(self):
        self.assertEqual(LayananExpress.__mro__[:3], (LayananExpress, AsuransiMixin, Layanan))

    def test_layanan_abstrak(self):
        with self.assertRaises(TypeError):
            Layanan()

    def test_kode_layanan(self):
        self.assertIsInstance(buat_layanan(" sdy "), LayananSameDay)
        with self.assertRaises(ValidasiError):
            buat_layanan("XYZ")


class TestPenyimpanan(unittest.TestCase):
    """Semua berkas ditulis ke folder sementara; folder data/ tidak disentuh."""

    def setUp(self):
        self._sementara = tempfile.TemporaryDirectory()
        self.folder = Path(self._sementara.name)

    def tearDown(self):
        self._sementara.cleanup()

    def test_berkas_baru_berheader(self):
        RiwayatCSV(self.folder / "riwayat_status.csv")
        self.assertEqual((self.folder / "riwayat_status.csv").read_text(encoding="utf-8").strip(),
                         "resi,waktu,status,keterangan")

    def test_simpan_cari_dan_ganti(self):
        paket_csv = PaketCSV(self.folder / "paket.csv")
        paket = buat_paket()
        paket_csv.simpan(paket)
        paket.ubah_status("DALAM_PERJALANAN", "", WAKTU)
        paket_csv.simpan(paket)
        self.assertEqual(len(paket_csv.muat_semua()), 1)
        self.assertEqual(paket_csv.cari("pkt0001").status, "DALAM_PERJALANAN")

    def test_data_contoh_terbaca(self):
        # data/ bertambah saat aplikasi dicoba, jadi yang dicek hanya enam paket contoh di awal berkas
        shutil.copy(FOLDER_DATA / "paket.csv", self.folder / "paket.csv")
        semua = PaketCSV(self.folder / "paket.csv").muat_semua()
        self.assertEqual([p.resi for p in semua[:6]],
                         ["PKT0001", "PKT0002", "PKT0003", "PKT0004", "PKT0005", "PKT0006"])

    def test_csv_rusak(self):
        paket_csv = PaketCSV(self.folder / "paket.csv")
        paket_csv.simpan(buat_paket())
        with open(self.folder / "paket.csv", "a", encoding="utf-8") as berkas:
            berkas.write("PKT0002,Ani,081234560001,Jl,Budi,081234560002,Jl,Buku,berat?,0,REG,0,DITERIMA,x,x\n")
        with self.assertRaises(PenyimpananError) as hasil:
            paket_csv.muat_semua()
        self.assertIn("paket.csv baris 3", str(hasil.exception))

    def test_tidak_ada_sisa_tmp(self):
        PaketCSV(self.folder / "paket.csv").simpan(buat_paket())
        self.assertEqual([p.name for p in self.folder.iterdir()], ["paket.csv"])


PENGIRIM = ("Ani Lestari", "081234560001", "Jl. Mawar 1, Kota Contoh")
PENERIMA = ("Budi Santoso", "081234560002", "Jl. Melati 2, Kota Contoh")


class TestSistem(unittest.TestCase):
    def setUp(self):
        self._sementara = tempfile.TemporaryDirectory()
        self.folder = Path(self._sementara.name)

    def tearDown(self):
        self._sementara.cleanup()

    def rakit(self):
        """Objek baru dari berkas yang sama, seperti aplikasi dibuka ulang."""
        return SistemPengiriman(PaketCSV(self.folder / "paket.csv"), RiwayatCSV(self.folder / "riwayat_status.csv"))

    def isi_berkas(self):
        return [(self.folder / n).read_text(encoding="utf-8") for n in ("paket.csv", "riwayat_status.csv")]

    def test_alur_penuh_dan_buka_ulang(self):
        sistem = self.rakit()
        paket, estimasi = sistem.buat_pengiriman(PENGIRIM, PENERIMA, "Buku", 4.2, 150000, "reg")
        self.assertEqual((paket.resi, paket.biaya, estimasi), ("PKT0001", 23000, "3 sampai 5 hari"))
        sistem.perbarui_status("pkt0001", "DALAM_PERJALANAN", "Berangkat")
        sistem = self.rakit()
        paket, riwayat = sistem.lacak("PKT0001")
        self.assertEqual(paket.status, "DALAM_PERJALANAN")
        self.assertEqual([r.status for r in riwayat], ["DITERIMA", "DALAM_PERJALANAN"])
        kedua, _ = sistem.buat_pengiriman(PENGIRIM, PENERIMA, "Sepatu", 2.3, 400000, "EXP")
        self.assertEqual((kedua.resi, kedua.biaya), ("PKT0002", 32000))

    def test_transisi_tidak_sah_tidak_mengubah_berkas(self):
        sistem = self.rakit()
        sistem.buat_pengiriman(PENGIRIM, PENERIMA, "Buku", 1, 0, "REG")
        sebelum = self.isi_berkas()
        with self.assertRaises(TransisiStatusError):
            sistem.perbarui_status("PKT0001", "TERKIRIM", "")
        self.assertEqual(self.isi_berkas(), sebelum)

    def test_input_salah_tidak_menyimpan(self):
        sistem = self.rakit()
        with self.assertRaises(ValidasiError):
            sistem.buat_pengiriman(PENGIRIM, PENERIMA, "Lemari", 6, 0, "SDY")
        with self.assertRaises(ValidasiError):
            sistem.buat_pengiriman(PENGIRIM, PENERIMA, "Buku", 1, 0, "XYZ")
        self.assertEqual(len((self.folder / "paket.csv").read_text(encoding="utf-8").splitlines()), 1)

    def test_rekap(self):
        sistem = self.rakit()
        sistem.buat_pengiriman(PENGIRIM, PENERIMA, "Buku", 4.2, 0, "REG")
        sistem.buat_pengiriman(PENGIRIM, PENERIMA, "Sepatu", 2.3, 400000, "EXP")
        sistem.buat_pengiriman(PENGIRIM, PENERIMA, "Tas", 1, 0, "REG")
        self.assertEqual(sistem.rekap("layanan"), [("EXP", 1, 32000), ("REG", 2, 34000)])
        self.assertEqual(sistem.rekap("status"), [("DITERIMA", 3, 66000)])

    def test_rekap_kosong(self):
        self.assertEqual(self.rakit().rekap("status"), [])


if __name__ == "__main__":
    unittest.main()
