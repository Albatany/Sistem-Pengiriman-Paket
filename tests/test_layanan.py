import unittest

from pengiriman.exceptions import ValidasiError
from pengiriman.layanan.dasar import AsuransiMixin, Layanan
from pengiriman.layanan.jenis import LayananExpress, LayananReguler, LayananSameDay, buat_layanan


class TestLayanan(unittest.TestCase):
    def test_tiga_contoh_biaya(self):
        self.assertEqual(LayananReguler().hitung_biaya(4.2, 0), 23000)
        self.assertEqual(LayananExpress().hitung_biaya(2.3, 400000), 32000)
        self.assertEqual(LayananSameDay().hitung_biaya(1, 100000), 43500)

    def test_batas_berat(self):
        for layanan, batas in ((LayananReguler(), 30), (LayananExpress(), 20), (LayananSameDay(), 5)):
            layanan.hitung_biaya(batas, 0)
            with self.assertRaises(ValidasiError):
                layanan.hitung_biaya(batas + 0.1, 0)

    def test_mro_express(self):
        self.assertEqual(LayananExpress.__mro__[:3], (LayananExpress, AsuransiMixin, Layanan))

    def test_layanan_abstrak(self):
        with self.assertRaises(TypeError):
            Layanan()

    def test_kode_layanan(self):
        self.assertIsInstance(buat_layanan(" sdy "), LayananSameDay)
        with self.assertRaises(ValidasiError):
            buat_layanan("XYZ")


if __name__ == "__main__":
    unittest.main()
