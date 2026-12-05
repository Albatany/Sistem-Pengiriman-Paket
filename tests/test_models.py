import unittest

from pengiriman.exceptions import TransisiStatusError, ValidasiError
from pengiriman.models.akun import Akun, hash_sandi
from pengiriman.models.kontak import Kontak
from pengiriman.models.paket import Paket
from pengiriman.models.status import LABEL_STATUS, TRANSISI_SAH, RiwayatStatus
from tests.bantuan import WAKTU, buat_admin, buat_paket, buat_pengirim


class TestKontak(unittest.TestCase):
    def test_validasi(self):
        with self.assertRaises(ValidasiError):
            Kontak("", "081234560001", "Jl. Mawar 1")
        with self.assertRaises(ValidasiError):
            Kontak("Ani", "08abc", "Jl. Mawar 1")
        self.assertEqual(Kontak("Ani", "+6281200000203", "Jl. Mawar 1").telepon, "+6281200000203")


class TestPaket(unittest.TestCase):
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

    def test_validasi_berat_dan_nilai(self):
        for berat in (0, -1, float("nan"), float("inf")):
            with self.assertRaises(ValidasiError):
                buat_paket(berat=berat)
        with self.assertRaises(ValidasiError):
            buat_paket(nilai=-1)

    def test_ke_baris_urut_kolom(self):
        self.assertEqual(list(buat_paket().ke_baris()), Paket.KOLOM)

    def test_urutan_status_di_menu_admin(self):
        self.assertEqual(list(TRANSISI_SAH), ["DITERIMA", "DALAM_PERJALANAN", "DALAM_PENGANTARAN",
                                              "TERKIRIM", "GAGAL_KIRIM", "DIRETUR"])

    def test_riwayat_keterangan_bawaan(self):
        riwayat = RiwayatStatus("PKT0001", "DITERIMA", WAKTU, "")
        self.assertEqual(riwayat.ke_baris()["keterangan"], LABEL_STATUS["DITERIMA"])
        with self.assertRaises(ValidasiError):
            RiwayatStatus("PKT0001", "HILANG", WAKTU, "")


class TestAkun(unittest.TestCase):
    def test_sandi_disimpan_sebagai_hash(self):
        pengirim = buat_pengirim()
        self.assertNotIn("rahasia1", pengirim.ke_baris()["hash_sandi"])
        self.assertTrue(pengirim.cocokkan_sandi("rahasia1"))
        self.assertFalse(pengirim.cocokkan_sandi("salah"))

    def test_boleh_akses_polimorfik(self):
        paket_ani = buat_paket(pemilik="ani")
        self.assertTrue(buat_pengirim("ani").boleh_akses(paket_ani))
        self.assertFalse(buat_pengirim("budi").boleh_akses(paket_ani))
        self.assertTrue(buat_admin().boleh_akses(paket_ani))

    def test_akun_abstrak(self):
        with self.assertRaises(TypeError):
            Akun("x", hash_sandi("x"), "X")

    def test_ke_baris_pengirim_memuat_kontak(self):
        baris = buat_pengirim().ke_baris()
        self.assertEqual((baris["peran"], baris["telepon"]), ("pengirim", "081234560001"))
        self.assertEqual(list(baris), Akun.KOLOM)


if __name__ == "__main__":
    unittest.main()
