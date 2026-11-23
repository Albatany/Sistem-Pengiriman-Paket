import unittest
from datetime import datetime

from pengiriman.exceptions import TransisiStatusError, ValidasiError
from pengiriman.models.kontak import Kontak
from pengiriman.models.paket import Paket
from pengiriman.models.status import RiwayatStatus, StatusPengiriman as S

WAKTU = datetime(2026, 11, 20, 9, 30)


def buat_paket(resi="PKT0001", berat=4.2, nilai=150000, deskripsi="Buku"):
    return Paket(resi, Kontak("Ani", "081234560001", "Jl. Mawar 1"),
                 Kontak("Budi", "+6281234560002", "Jl. Melati 2"),
                 deskripsi, berat, nilai, "REG", WAKTU)


class TestKontak(unittest.TestCase):
    def test_kontak_valid_dan_spasi_dibuang(self):
        kontak = Kontak("  Ani  ", "081234560001", "Jl. Mawar 1")
        self.assertEqual(kontak.nama, "Ani")
        self.assertEqual(str(kontak), "Ani (081234560001), Jl. Mawar 1")

    def test_nama_dan_alamat_wajib_isi(self):
        with self.assertRaises(ValidasiError):
            Kontak("   ", "081234560001", "Jl. Mawar 1")
        with self.assertRaises(ValidasiError):
            Kontak("Ani", "081234560001", "")

    def test_telepon_8_sampai_15_digit(self):
        Kontak("Ani", "12345678", "Jl. Mawar 1")
        Kontak("Ani", "+123456789012345", "Jl. Mawar 1")
        for salah in ("1234567", "1234567890123456", "0812-3456", "08123abc9", "+", ""):
            with self.subTest(telepon=salah), self.assertRaises(ValidasiError):
                Kontak("Ani", salah, "Jl. Mawar 1")

    def test_kontak_tidak_bisa_diubah(self):
        with self.assertRaises(AttributeError):
            Kontak("Ani", "081234560001", "Jl. Mawar 1").nama = "Lain"


class TestValidasiPaket(unittest.TestCase):
    def test_berat_harus_lebih_dari_nol_dan_angka_wajar(self):
        for salah in (0, -1, float("nan"), float("inf")):
            with self.subTest(berat=salah), self.assertRaises(ValidasiError):
                buat_paket(berat=salah)

    def test_nilai_barang_tidak_negatif(self):
        buat_paket(nilai=0)
        with self.assertRaises(ValidasiError):
            buat_paket(nilai=-1)

    def test_deskripsi_wajib_isi(self):
        with self.assertRaises(ValidasiError):
            buat_paket(deskripsi="  ")

    def test_biaya_tidak_negatif(self):
        with self.assertRaises(ValidasiError):
            buat_paket().tetapkan_biaya(-1)

    def test_status_tidak_punya_setter(self):
        with self.assertRaises(AttributeError):
            buat_paket().status = S.TERKIRIM


class TestUbahStatus(unittest.TestCase):
    def test_transisi_sah_mengembalikan_riwayat(self):
        paket = buat_paket()
        nanti = datetime(2026, 11, 21, 8, 0)
        riwayat = paket.ubah_status(S.DALAM_PERJALANAN, "Berangkat", nanti)
        self.assertIsInstance(riwayat, RiwayatStatus)
        self.assertEqual((riwayat.resi, riwayat.status, riwayat.waktu), (paket.resi, S.DALAM_PERJALANAN, nanti))
        self.assertEqual(paket.status, S.DALAM_PERJALANAN)
        self.assertEqual(paket.diperbarui_pada, nanti)

    def test_transisi_tidak_sah_ditolak_dan_status_tetap(self):
        paket = buat_paket()
        with self.assertRaises(TransisiStatusError) as konteks:
            paket.ubah_status(S.TERKIRIM, "", WAKTU)
        self.assertEqual(paket.status, S.DITERIMA)
        self.assertIn("DALAM_PERJALANAN", str(konteks.exception))   # pesan menyebut status sah berikutnya


class TestSerialisasiDanMagicMethod(unittest.TestCase):
    def test_ke_baris_dan_dari_baris_bolak_balik(self):
        paket = buat_paket()
        paket.tetapkan_biaya(23000)
        baris = paket.ke_baris()
        self.assertEqual(list(baris), Paket.KOLOM)
        salinan = Paket.dari_baris({kolom: str(nilai) for kolom, nilai in baris.items()})   # CSV selalu teks
        self.assertEqual(salinan.ke_baris(), baris)

    def test_sama_jika_resi_sama_dan_urut_menurut_resi(self):
        satu, dua = buat_paket("PKT0001"), buat_paket("PKT0002")
        self.assertEqual(satu, buat_paket("PKT0001", berat=1))
        self.assertNotEqual(satu, dua)
        self.assertEqual(sorted([dua, satu]), [satu, dua])

    def test_str_dan_repr(self):
        paket = buat_paket()
        self.assertEqual(str(paket), "PKT0001 Buku (DITERIMA)")
        self.assertEqual(repr(paket), "Paket(resi='PKT0001', status=DITERIMA)")


if __name__ == "__main__":
    unittest.main()
