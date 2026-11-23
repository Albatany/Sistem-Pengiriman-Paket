import unittest
from datetime import datetime

from pengiriman.models.status import RiwayatStatus, StatusPengiriman as S


class TestTransisiStatus(unittest.TestCase):
    def test_alur_normal_sah(self):
        urutan = [S.DITERIMA, S.DALAM_PERJALANAN, S.DALAM_PENGANTARAN, S.TERKIRIM]
        for asal, tujuan in zip(urutan, urutan[1:]):
            self.assertTrue(asal.bisa_ke(tujuan), f"{asal.name} -> {tujuan.name}")

    def test_cabang_gagal_kirim(self):
        self.assertTrue(S.DALAM_PENGANTARAN.bisa_ke(S.GAGAL_KIRIM))
        self.assertTrue(S.GAGAL_KIRIM.bisa_ke(S.DALAM_PENGANTARAN))
        self.assertTrue(S.GAGAL_KIRIM.bisa_ke(S.DIRETUR))

    def test_transisi_tidak_sah(self):
        self.assertFalse(S.DITERIMA.bisa_ke(S.TERKIRIM))            # melompat
        self.assertFalse(S.DALAM_PERJALANAN.bisa_ke(S.DITERIMA))    # mundur
        self.assertFalse(S.DITERIMA.bisa_ke(S.DITERIMA))            # status sama
        self.assertFalse(S.DALAM_PERJALANAN.bisa_ke(S.GAGAL_KIRIM))

    def test_status_akhir_tidak_punya_tujuan(self):
        for akhir in (S.TERKIRIM, S.DIRETUR):
            self.assertEqual(akhir.tujuan_sah(), [])
            self.assertFalse(any(akhir.bisa_ke(status) for status in S))

    def test_setiap_status_punya_aturan(self):
        for status in S:
            self.assertIsInstance(status.tujuan_sah(), list)


class TestRiwayatStatus(unittest.TestCase):
    def setUp(self):
        self.riwayat = RiwayatStatus("PKT0001", S.DALAM_PERJALANAN,
                                     datetime(2026, 11, 20, 9, 30), "Berangkat dari gudang")

    def test_ke_baris_dan_dari_baris_bolak_balik(self):
        baris = self.riwayat.ke_baris()
        self.assertEqual(baris, {"resi": "PKT0001", "waktu": "2026-11-20T09:30:00",
                                 "status": "DALAM_PERJALANAN", "keterangan": "Berangkat dari gudang"})
        salinan = RiwayatStatus.dari_baris(baris)
        self.assertEqual(salinan.ke_baris(), baris)
        self.assertEqual(salinan.waktu, datetime(2026, 11, 20, 9, 30))

    def test_tidak_bisa_diubah(self):
        with self.assertRaises(AttributeError):
            self.riwayat.status = S.TERKIRIM

    def test_keterangan_kosong_memakai_label_status(self):
        riwayat = RiwayatStatus("PKT0001", S.TERKIRIM, datetime(2026, 11, 20), "")
        self.assertEqual(riwayat.keterangan, S.TERKIRIM.value)

    def test_ringkasan(self):
        self.assertEqual(self.riwayat.ringkasan(),
                         "2026-11-20 09:30  DALAM_PERJALANAN   Berangkat dari gudang")


if __name__ == "__main__":
    unittest.main()
