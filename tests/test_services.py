import shutil
import tempfile
import unittest
from pathlib import Path

from pengiriman.exceptions import (LoginGagalError, PaketTidakDitemukanError, PenyimpananError,
                                   TransisiStatusError, ValidasiError)
from pengiriman.models.akun import Admin, Pengirim
from pengiriman.services.auth_service import AuthService
from pengiriman.services.laporan_service import LaporanService
from pengiriman.services.pengiriman_service import PengirimanService
from pengiriman.services.tracking_service import TrackingService
from pengiriman.storage.akun_repo import AkunRepository
from pengiriman.storage.paket_repo import PaketRepository
from pengiriman.storage.riwayat_repo import RiwayatRepository
from tests.bantuan import PENERIMA, buat_admin, buat_paket, buat_pengirim

FOLDER_DATA = Path(__file__).resolve().parent.parent / "data"


class TesDenganFolderSementara(unittest.TestCase):
    def setUp(self):
        self._sementara = tempfile.TemporaryDirectory()
        self.folder = Path(self._sementara.name)
        self.paket_repo = PaketRepository(self.folder / "paket.csv")
        self.riwayat_repo = RiwayatRepository(self.folder / "riwayat_status.csv")

    def tearDown(self):
        self._sementara.cleanup()

    def isi_berkas(self):
        return [(self.folder / n).read_text(encoding="utf-8") for n in ("paket.csv", "riwayat_status.csv")]


class TestPenyimpanan(TesDenganFolderSementara):
    def test_berkas_baru_berheader(self):
        self.assertEqual(self.isi_berkas()[1].strip(), "resi,waktu,status,keterangan")

    def test_simpan_mengganti_paket_yang_sama(self):
        paket = buat_paket()
        self.paket_repo.simpan(paket)
        paket.ubah_status("DALAM_PERJALANAN", "", paket.dibuat_pada)
        self.paket_repo.simpan(paket)
        self.assertEqual(len(self.paket_repo.muat_semua()), 1)
        self.assertEqual(self.paket_repo.cari(" pkt0001 ").status, "DALAM_PERJALANAN")

    def test_csv_rusak(self):
        self.paket_repo.simpan(buat_paket())
        with open(self.folder / "paket.csv", "a", encoding="utf-8") as berkas:
            berkas.write("PKT0002,ani,Ani,081234560001,Jl,Budi,081234560002,Jl,Buku,berat?,0,REG,0,DITERIMA,x,x\n")
        with self.assertRaises(PenyimpananError) as hasil:
            self.paket_repo.muat_semua()
        self.assertIn("paket.csv baris 3", str(hasil.exception))

    def test_akun_terbaca_sesuai_peran(self):
        repo = AkunRepository(self.folder / "akun.csv")
        repo.simpan_semua([buat_admin(), buat_pengirim()])
        self.assertIsInstance(repo.cari("admin"), Admin)
        self.assertIsInstance(repo.cari("ani"), Pengirim)
        self.assertIsNone(repo.cari("tidakada"))

    def test_data_contoh_terbaca(self):
        for nama in ("akun.csv", "paket.csv"):
            shutil.copy(FOLDER_DATA / nama, self.folder / nama)
        akun = AkunRepository(self.folder / "akun.csv")
        self.assertEqual([a.username for a in akun.muat_semua()[:3]], ["admin", "tokobuku", "seruni"])
        semua = PaketRepository(self.folder / "paket.csv").muat_semua()
        self.assertEqual([p.resi for p in semua[:6]], [f"PKT000{i}" for i in range(1, 7)])


class TestLogin(TesDenganFolderSementara):
    def setUp(self):
        super().setUp()
        repo = AkunRepository(self.folder / "akun.csv")
        repo.simpan_semua([buat_admin(), buat_pengirim()])
        self.auth = AuthService(repo)

    def test_login_berhasil_mengembalikan_peran(self):
        self.assertIsInstance(self.auth.login("admin", "admin123"), Admin)
        self.assertIsInstance(self.auth.login("ani", "rahasia1"), Pengirim)

    def test_login_gagal(self):
        for username, sandi in (("admin", "salah"), ("tidakada", "admin123"), ("", "")):
            with self.assertRaises(LoginGagalError):
                self.auth.login(username, sandi)


class TestProsesBisnis(TesDenganFolderSementara):
    def setUp(self):
        super().setUp()
        self.ani = buat_pengirim("ani")

    def layanan(self):
        paket_repo = PaketRepository(self.folder / "paket.csv")
        riwayat_repo = RiwayatRepository(self.folder / "riwayat_status.csv")
        return (PengirimanService(paket_repo, riwayat_repo), TrackingService(paket_repo, riwayat_repo),
                LaporanService(paket_repo))

    def test_alur_penuh_dan_buka_ulang(self):
        kirim, lacak, _ = self.layanan()
        paket, estimasi = kirim.buat_pengiriman(self.ani, PENERIMA, "Buku", 4.2, 150000, "reg")
        self.assertEqual((paket.resi, paket.pemilik, paket.biaya, estimasi), ("PKT0001", "ani", 23000, "3 sampai 5 hari"))
        lacak.perbarui_status("pkt0001", "DALAM_PERJALANAN", "Berangkat")
        kirim, lacak, _ = self.layanan()
        paket, riwayat = lacak.lacak("PKT0001", self.ani)
        self.assertEqual(paket.status, "DALAM_PERJALANAN")
        self.assertEqual([r.status for r in riwayat], ["DITERIMA", "DALAM_PERJALANAN"])
        kedua, _ = kirim.buat_pengiriman(self.ani, PENERIMA, "Sepatu", 2.3, 400000, "EXP")
        self.assertEqual((kedua.resi, kedua.biaya), ("PKT0002", 32000))

    def test_transisi_tidak_sah_tidak_mengubah_berkas(self):
        kirim, lacak, _ = self.layanan()
        kirim.buat_pengiriman(self.ani, PENERIMA, "Buku", 1, 0, "REG")
        sebelum = self.isi_berkas()
        with self.assertRaises(TransisiStatusError):
            lacak.perbarui_status("PKT0001", "TERKIRIM", "")
        self.assertEqual(self.isi_berkas(), sebelum)

    def test_input_salah_tidak_menyimpan(self):
        kirim, _, _ = self.layanan()
        with self.assertRaises(ValidasiError):
            kirim.buat_pengiriman(self.ani, PENERIMA, "Lemari", 6, 0, "SDY")
        with self.assertRaises(ValidasiError):
            kirim.buat_pengiriman(self.ani, PENERIMA, "Buku", 1, 0, "XYZ")
        self.assertEqual(len(self.isi_berkas()[0].splitlines()), 1)

    def test_pengirim_hanya_melihat_paket_sendiri(self):
        kirim, lacak, _ = self.layanan()
        kirim.buat_pengiriman(self.ani, PENERIMA, "Buku", 1, 0, "REG")
        kirim.buat_pengiriman(buat_pengirim("budi"), PENERIMA, "Tas", 1, 0, "REG")
        self.assertEqual([p.resi for p in lacak.daftar_paket(self.ani)], ["PKT0001"])
        self.assertEqual(len(lacak.daftar_paket(buat_admin())), 2)
        with self.assertRaises(PaketTidakDitemukanError):
            lacak.lacak("PKT0002", self.ani)
        self.assertEqual(lacak.lacak("PKT0002", buat_admin())[0].pemilik, "budi")

    def test_cek_ongkir_semua_layanan(self):
        kirim, _, _ = self.layanan()
        hasil = [(layanan.KODE, biaya) for layanan, biaya in kirim.cek_ongkir(6, 0)]
        self.assertEqual(hasil, [("REG", 26000), ("EXP", 45000), ("SDY", None)])
        with self.assertRaises(ValidasiError):
            kirim.cek_ongkir(0, 0)

    def test_rekap_dan_total(self):
        kirim, _, laporan = self.layanan()
        kirim.buat_pengiriman(self.ani, PENERIMA, "Buku", 4.2, 0, "REG")
        kirim.buat_pengiriman(self.ani, PENERIMA, "Sepatu", 2.3, 400000, "EXP")
        kirim.buat_pengiriman(self.ani, PENERIMA, "Tas", 1, 0, "REG")
        self.assertEqual(laporan.rekap("layanan"), [("EXP", 1, 32000), ("REG", 2, 34000)])
        self.assertEqual(laporan.rekap("status"), [("DITERIMA", 3, 66000)])
        self.assertEqual(laporan.total(), (3, 66000))

    def test_rekap_kosong(self):
        _, _, laporan = self.layanan()
        self.assertEqual((laporan.rekap("status"), laporan.total()), ([], (0, 0)))


if __name__ == "__main__":
    unittest.main()
