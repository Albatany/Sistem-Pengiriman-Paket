"""Proses bisnis: buat pengiriman, perbarui status, lacak paket, dan rekap."""
from datetime import datetime

from layanan import buat_layanan
from model import Kontak, Paket, RiwayatStatus


# [MATERI] Hubungan Antar Kelas (is-a dan has-a): SistemPengiriman has-a PaketCSV dan RiwayatCSV.
class SistemPengiriman:
    """Mengatur alur keempat proses. Aturan data ada di Paket, tarif di Layanan, berkas di penyimpanan."""

    def __init__(self, paket_csv, riwayat_csv):
        self._paket_csv = paket_csv
        self._riwayat_csv = riwayat_csv

    def buat_pengiriman(self, pengirim, penerima, deskripsi, berat_kg, nilai_barang, kode_layanan):
        """pengirim dan penerima berupa tuple (nama, telepon, alamat). Mengembalikan (paket, estimasi)."""
        layanan = buat_layanan(kode_layanan)
        waktu = datetime.now()
        paket = Paket(self._resi_berikutnya(), Kontak(*pengirim), Kontak(*penerima),
                      deskripsi, berat_kg, nilai_barang, layanan.KODE, waktu)
        # [MATERI] Polimorfisme: sistem tidak tahu jenis layanannya; hitung_biaya() dan estimasi() mengikuti objek aslinya.
        paket.tetapkan_biaya(layanan.hitung_biaya(paket))
        self._paket_csv.simpan(paket)
        # shortcut: dua CSV ditulis berurutan, tidak atomik; jika program mati di antaranya riwayat awal hilang. Pakai database bila perlu transaksi.
        self._riwayat_csv.tambah(RiwayatStatus(paket.resi, paket.status, waktu, ""))
        return paket, layanan.estimasi()

    def _resi_berikutnya(self):
        """PKT + nomor urut 4 digit, misalnya PKT0007. Nomor urut = nomor terbesar di CSV + 1."""
        terakhir = 0
        for paket in self._paket_csv.muat_semua():
            terakhir = max(terakhir, int(paket.resi[3:]))
        # shortcut: maksimal 9999 paket; tambah digit urutan jika lebih.
        return f"PKT{terakhir + 1:04d}"

    def perbarui_status(self, resi, status_baru, keterangan):
        """Ubah status paket, simpan paket, lalu tambah satu baris riwayat."""
        paket = self._paket_csv.cari(resi)
        riwayat = paket.ubah_status(status_baru, keterangan, datetime.now())   # TransisiStatusError jika tidak sah
        self._paket_csv.simpan(paket)
        self._riwayat_csv.tambah(riwayat)
        return riwayat

    def lacak(self, resi):
        """Data paket dan seluruh riwayatnya, gabungan paket.csv dan riwayat_status.csv."""
        paket = self._paket_csv.cari(resi)
        return paket, self._riwayat_csv.untuk_resi(paket.resi)

    def semua_paket(self):
        return self._paket_csv.muat_semua()

    def rekap(self, berdasarkan):
        """Daftar (label, jumlah paket, total biaya) per status atau per kode layanan, urut menurut label."""
        jumlah = {}
        total = {}
        for paket in self._paket_csv.muat_semua():
            label = paket.status if berdasarkan == "status" else paket.kode_layanan
            jumlah[label] = jumlah.get(label, 0) + 1
            total[label] = total.get(label, 0) + paket.biaya
        return [(label, jumlah[label], total[label]) for label in sorted(jumlah)]
