import unittest
from types import SimpleNamespace

from pengiriman.exceptions import ValidasiError
from pengiriman.layanan.dasar import AsuransiMixin, Layanan
from pengiriman.layanan.jenis import LayananExpress, LayananReguler, LayananSameDay
from pengiriman.layanan.registri import buat_layanan, daftar_layanan
from pengiriman.utils import rupiah


def paket(berat, nilai=0):
    # hitung_biaya hanya butuh berat_kg dan nilai_barang, jadi objek sederhana sudah cukup
    return SimpleNamespace(berat_kg=berat, nilai_barang=nilai)


class TestBiaya(unittest.TestCase):
    def test_tiga_contoh_dari_aturan_bisnis(self):
        self.assertEqual(LayananReguler().hitung_biaya(paket(4.2)), 23000)
        self.assertEqual(LayananExpress().hitung_biaya(paket(2.3, 400000)), 32000)
        self.assertEqual(LayananSameDay().hitung_biaya(paket(1, 100000)), 43500)

    def test_berat_dibulatkan_ke_atas(self):
        self.assertEqual(LayananReguler().hitung_biaya(paket(0.1)), 8000 + 3000)
        self.assertEqual(LayananReguler().hitung_biaya(paket(2.0)), 8000 + 2 * 3000)

    def test_batas_berat_tiap_layanan(self):
        for layanan, batas in ((LayananReguler(), 30), (LayananExpress(), 20), (LayananSameDay(), 5)):
            with self.subTest(layanan=layanan.KODE):
                layanan.hitung_biaya(paket(batas))   # tepat di batas masih boleh
                with self.assertRaises(ValidasiError):
                    layanan.hitung_biaya(paket(batas + 0.1))

    def test_polimorfisme_lewat_tipe_layanan(self):
        hasil = {}
        for layanan in daftar_layanan():
            self.assertIsInstance(layanan, Layanan)
            biaya = layanan.hitung_biaya(paket(1, 100000))
            self.assertIsInstance(biaya, int)
            self.assertGreaterEqual(biaya, 0)
            hasil[layanan.KODE] = (biaya, layanan.estimasi())
        self.assertEqual(hasil, {"REG": (11000, "3 sampai 5 hari"), "EXP": (20500, "1 sampai 2 hari"),
                                 "SDY": (43500, "hari yang sama")})


class TestHirarki(unittest.TestCase):
    def test_mro_layanan_express(self):
        self.assertEqual(LayananExpress.__mro__[:3], (LayananExpress, AsuransiMixin, Layanan))
        self.assertEqual(LayananSameDay.__mro__[:4], (LayananSameDay, LayananExpress, AsuransiMixin, Layanan))

    def test_layanan_abstrak_tidak_bisa_dibuat(self):
        with self.assertRaises(TypeError):
            Layanan()


class TestRegistri(unittest.TestCase):
    def test_kode_tidak_peka_huruf(self):
        self.assertIsInstance(buat_layanan(" sdy "), LayananSameDay)

    def test_kode_tidak_terdaftar(self):
        with self.assertRaises(ValidasiError):
            buat_layanan("XYZ")


class TestRupiah(unittest.TestCase):
    def test_format(self):
        self.assertEqual(rupiah(43500), "Rp 43.500")
        self.assertEqual(rupiah(0), "Rp 0")


if __name__ == "__main__":
    unittest.main()
