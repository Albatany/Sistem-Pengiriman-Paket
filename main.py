"""Titik masuk dan menu teks. Hanya bertanya ke pengguna dan mencetak hasil; aturan bisnis ada di berkas lain."""
import os
import sys
from pathlib import Path

from layanan import DAFTAR_LAYANAN
from model import TRANSISI_SAH, PengirimanError, ValidasiError, cek_telepon, rupiah
from penyimpanan import PaketCSV, RiwayatCSV
from sistem import SistemPengiriman

MENU = """
Pengiriman Paket by Kelompok 5
1. Buat pengiriman
2. Perbarui status
3. Lacak paket
4. Rekap
5. Daftar semua paket
0. Keluar"""


def bersihkan_layar():
    """Bersihkan layar supaya teks lama tidak menumpuk. Dilewati jika keluaran bukan terminal."""
    if sys.stdout.isatty():
        os.system("cls" if os.name == "nt" else "clear")


def tunggu_enter():
    input("\nTekan Enter untuk kembali ke menu...")


def tanya_angka(teks, jenis):
    """Ulangi pertanyaan sampai jawaban bisa diubah ke angka (jenis = float atau int). Koma dianggap titik."""
    while True:
        try:
            return jenis(input(teks).strip().replace(",", "."))
        except ValueError:
            print("Format angka salah, coba lagi.")


def tanya_telepon(peran):
    """Ulangi pertanyaan sampai telepon lolos cek_telepon, jadi huruf langsung ditolak saat diketik."""
    while True:
        try:
            return cek_telepon(input(f"Telepon {peran}: "))
        except ValidasiError as e:
            print(f"{e} Coba lagi.")


def tanya_kontak(peran):
    """Tuple (nama, telepon, alamat). Nama dan alamat divalidasi oleh Kontak."""
    return (input(f"Nama {peran}: "), tanya_telepon(peran), input(f"Alamat {peran}: "))


def tampilkan_daftar(baris):
    """Cetak daftar bernomor dari daftar teks."""
    if not baris:
        print("  (tidak ada data)")
    for nomor, teks in enumerate(baris, 1):
        print(f"{nomor:>3}. {teks}")


def tampilkan_paket(paket):
    """Cetak detail satu paket."""
    print(f"Resi         : {paket.resi}")
    print(f"Layanan      : {paket.kode_layanan}")
    print(f"Pengirim     : {paket.pengirim.nama} ({paket.pengirim.telepon}), {paket.pengirim.alamat}")
    print(f"Penerima     : {paket.penerima.nama} ({paket.penerima.telepon}), {paket.penerima.alamat}")
    print(f"Barang       : {paket.deskripsi}, {paket.berat_kg} kg, nilai {rupiah(paket.nilai_barang)}")
    print(f"Biaya        : {rupiah(paket.biaya)}")
    print(f"Status       : {paket.status}")
    print(f"Dibuat       : {paket.dibuat_pada:%Y-%m-%d %H:%M}")
    print(f"Diperbarui   : {paket.diperbarui_pada:%Y-%m-%d %H:%M}")


# [MATERI] Hubungan Antar Kelas (is-a dan has-a): AplikasiCLI has-a SistemPengiriman.
class AplikasiCLI:
    """Lingkaran menu utama. Semua PengirimanError ditampilkan sebagai pesan, lalu kembali ke menu."""

    def __init__(self, sistem):
        self._sistem = sistem
        self._aksi = {"1": self._buat_pengiriman, "2": self._perbarui_status,
                      "3": self._lacak, "4": self._rekap, "5": self._daftar}

    def jalankan(self):
        try:
            while True:
                bersihkan_layar()
                print(MENU)
                pilihan = input("Pilih menu: ").strip()
                if pilihan == "0":
                    break
                if pilihan in self._aksi:
                    # [MATERI] Template Method and Exception Handling: error aplikasi jadi pesan, program tidak berhenti.
                    try:
                        self._aksi[pilihan]()
                    except PengirimanError as e:
                        print(f"GAGAL: {e}")
                else:
                    print("Menu tidak dikenal.")
                tunggu_enter()
        except (KeyboardInterrupt, EOFError):
            print()   # pindah baris setelah ^C atau ^D
        print("Sampai jumpa.")

    def _buat_pengiriman(self):
        print("\n-- Buat pengiriman --")
        pengirim = tanya_kontak("pengirim")
        penerima = tanya_kontak("penerima")
        deskripsi = input("Deskripsi barang: ")
        print("Layanan tersedia:")
        tampilkan_daftar([kelas().ringkasan() for kelas in DAFTAR_LAYANAN.values()])
        kode = input("Kode layanan: ")
        berat = tanya_angka("Berat (kg): ", float)
        nilai = tanya_angka("Nilai barang (Rp): ", int)
        paket, estimasi = self._sistem.buat_pengiriman(pengirim, penerima, deskripsi, berat, nilai, kode)
        print("\nPengiriman tersimpan.")
        tampilkan_paket(paket)
        print(f"Estimasi     : {estimasi}")

    def _perbarui_status(self):
        print("\n-- Perbarui status --")
        resi = input("Resi: ")
        paket, _ = self._sistem.lacak(resi)
        print(f"Status sekarang: {paket.status}")
        # semua status ditampilkan, bukan hanya yang sah, supaya penolakan oleh Paket bisa didemokan
        semua = list(TRANSISI_SAH)
        for nomor, status in enumerate(semua, 1):
            print(f"{nomor}. {status}")
        while True:
            nomor = tanya_angka("Nomor status baru: ", int)
            if 1 <= nomor <= len(semua):
                break
            print("Nomor tidak ada di daftar.")
        keterangan = input("Keterangan (boleh kosong): ").strip()
        riwayat = self._sistem.perbarui_status(resi, semua[nomor - 1], keterangan)
        print("Status diperbarui.")
        print(riwayat.ringkasan())

    def _lacak(self):
        print("\n-- Lacak paket --")
        paket, riwayat = self._sistem.lacak(input("Resi: "))
        tampilkan_paket(paket)
        print("Riwayat:")
        tampilkan_daftar([r.ringkasan() for r in riwayat])

    def _rekap(self):
        for judul, berdasarkan in (("Rekap per status", "status"), ("Rekap per layanan", "layanan")):
            print(f"\n-- {judul} --")
            tampilkan_daftar([f"{label:<18} {jumlah:>3} paket  {rupiah(total):>12}"
                              for label, jumlah, total in self._sistem.rekap(berdasarkan)])

    def _daftar(self):
        print("\n-- Daftar semua paket --")
        tampilkan_daftar([p.ringkasan() for p in self._sistem.semua_paket()])


def main():
    # jalur dihitung dari letak main.py, jadi aplikasi bisa dijalankan dari folder mana pun
    folder_data = Path(__file__).resolve().parent / "data"
    try:
        sistem = SistemPengiriman(PaketCSV(folder_data / "paket.csv"), RiwayatCSV(folder_data / "riwayat_status.csv"))
    except PengirimanError as e:
        print(f"GAGAL: {e}")
        return
    AplikasiCLI(sistem).jalankan()


if __name__ == "__main__":
    main()
