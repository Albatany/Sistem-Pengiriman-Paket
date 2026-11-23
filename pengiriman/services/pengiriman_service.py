"""Proses bisnis 1: membuat pengiriman baru."""
from datetime import datetime

from pengiriman.layanan.registri import buat_layanan
from pengiriman.models.kontak import Kontak
from pengiriman.models.paket import Paket
from pengiriman.models.status import RiwayatStatus


class PengirimanService:
    """Mengatur alur buat pengiriman: validasi, hitung biaya, beri resi, simpan paket dan riwayat awal."""

    def __init__(self, paket_repo, riwayat_repo, jam=datetime.now):
        # repo dan jam datang dari luar (main.py atau tes), jadi service tidak terikat ke CSV atau waktu nyata
        self._paket_repo = paket_repo
        self._riwayat_repo = riwayat_repo
        self._jam = jam

    def buat_pengiriman(self, pengirim, penerima, deskripsi, berat_kg, nilai_barang, kode_layanan):
        """pengirim dan penerima berupa tuple (nama, telepon, alamat). Mengembalikan (paket, estimasi)."""
        layanan = buat_layanan(kode_layanan)
        waktu = self._jam()
        paket = Paket(self._resi_berikutnya(), Kontak(*pengirim), Kontak(*penerima),
                      deskripsi, berat_kg, nilai_barang, layanan.KODE, waktu)
        # [MATERI] 4. Polymorphism: service tidak tahu jenis layanannya; hitung_biaya() dan estimasi() mengikuti objek aslinya.
        paket.tetapkan_biaya(layanan.hitung_biaya(paket))
        self._paket_repo.simpan(paket)
        # shortcut: dua CSV ditulis berurutan, tidak atomik; jika program mati di antaranya riwayat awal hilang. Pakai database bila perlu transaksi.
        self._riwayat_repo.tambah(RiwayatStatus(paket.resi, paket.status, waktu, ""))
        return paket, layanan.estimasi()

    def _resi_berikutnya(self) -> str:
        """PKT + nomor urut 4 digit, misalnya PKT0007. Urutan dihitung dari CSV, jadi tetap lanjut setelah aplikasi dibuka ulang."""
        terakhir = max((int(p.resi[3:]) for p in self._paket_repo.muat_semua()), default=0)
        # shortcut: maksimal 9999 paket; tambah digit urutan jika lebih.
        return f"PKT{terakhir + 1:04d}"
