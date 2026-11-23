import unittest
from datetime import datetime
from types import SimpleNamespace

from pengiriman.models.status import StatusPengiriman
from pengiriman.ui.tampilan import format_daftar, format_paket


class BendaPalsu:
    """Bukan Paket, bukan turunan apa pun; hanya punya ringkasan()."""

    def __init__(self, teks):
        self.teks = teks

    def ringkasan(self):
        return self.teks


class TestFormatDaftar(unittest.TestCase):
    def test_menerima_objek_apa_pun_yang_punya_ringkasan(self):
        self.assertEqual(format_daftar([BendaPalsu("satu"), BendaPalsu("dua")]), "  1. satu\n  2. dua")

    def test_daftar_kosong(self):
        self.assertEqual(format_daftar([]), "  (tidak ada data)")

    def test_objek_tanpa_ringkasan_gagal(self):
        with self.assertRaises(AttributeError):
            format_daftar([object()])


class TestFormatPaket(unittest.TestCase):
    def test_detail_paket_dari_objek_palsu(self):
        paket = SimpleNamespace(
            resi="PKT0001", kode_layanan="REG", pengirim="Ani", penerima="Budi",
            deskripsi="Buku", berat_kg=4.2, nilai_barang=150000, biaya=23000,
            status=StatusPengiriman.DITERIMA, dibuat_pada=datetime(2026, 11, 20, 9, 30),
            diperbarui_pada=datetime(2026, 11, 20, 9, 30))
        teks = format_paket(paket)
        self.assertIn("Resi         : PKT0001", teks)
        self.assertIn("Buku, 4.2 kg, nilai Rp 150.000", teks)
        self.assertIn("Biaya        : Rp 23.000", teks)
        self.assertIn("Status       : DITERIMA", teks)


if __name__ == "__main__":
    unittest.main()
