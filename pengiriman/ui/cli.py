"""Menu teks. Hanya bertanya ke pengguna dan mencetak hasil; aturan bisnis ada di service dan model."""
from pengiriman.exceptions import PengirimanError, ValidasiError
from pengiriman.layanan.registri import daftar_layanan
from pengiriman.models.kontak import cek_telepon
from pengiriman.models.status import StatusPengiriman
from pengiriman.ui.tampilan import format_daftar, format_paket

MENU = """
Pengiriman Paket by Kelompok 5
1. Buat pengiriman
2. Perbarui status
3. Lacak paket
4. Rekap
5. Daftar semua paket
0. Keluar"""


def tanya_angka(teks, ubah):
    """Ulangi pertanyaan sampai jawaban bisa diubah ke angka. Koma dianggap titik desimal."""
    while True:
        try:
            return ubah(input(teks).strip().replace(",", "."))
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


class AplikasiCLI:
    """Lingkaran menu utama. Semua PengirimanError ditampilkan sebagai pesan, lalu kembali ke menu."""

    def __init__(self, pengiriman_service, tracking_service, laporan_service):
        self._pengiriman = pengiriman_service
        self._tracking = tracking_service
        self._laporan = laporan_service
        self._aksi = {"1": self._buat_pengiriman, "2": self._perbarui_status,
                      "3": self._lacak, "4": self._rekap, "5": self._daftar}

    def jalankan(self):
        while True:
            print(MENU)
            try:
                pilihan = input("Pilih menu: ").strip()
                if pilihan == "0":
                    break
                aksi = self._aksi.get(pilihan)
                if aksi is None:
                    print("Menu tidak dikenal.")
                else:
                    aksi()
            except PengirimanError as e:
                print(f"GAGAL: {e}")
            except (KeyboardInterrupt, EOFError):
                print()   # pindah baris setelah ^C atau ^D
                break
        print("Sampai jumpa.")

    def _buat_pengiriman(self):
        print("\n-- Buat pengiriman --")
        pengirim = tanya_kontak("pengirim")
        penerima = tanya_kontak("penerima")
        deskripsi = input("Deskripsi barang: ")
        print("Layanan tersedia:")
        print(format_daftar(daftar_layanan()))
        kode = input("Kode layanan: ")
        berat = tanya_angka("Berat (kg): ", float)
        nilai = tanya_angka("Nilai barang (Rp): ", int)
        paket, estimasi = self._pengiriman.buat_pengiriman(pengirim, penerima, deskripsi, berat, nilai, kode)
        print("\nPengiriman tersimpan.")
        print(format_paket(paket))
        print(f"Estimasi     : {estimasi}")

    def _perbarui_status(self):
        print("\n-- Perbarui status --")
        resi = input("Resi: ")
        paket, _ = self._tracking.lacak(resi)
        print(f"Status sekarang: {paket.status.name}")
        status = self._pilih_status()
        keterangan = input("Keterangan (boleh kosong): ").strip()
        riwayat = self._tracking.perbarui_status(resi, status, keterangan)
        print("Status diperbarui.")
        print(riwayat.ringkasan())

    def _pilih_status(self):
        # semua status ditampilkan, bukan hanya yang sah, supaya penolakan oleh Paket bisa didemokan
        semua = list(StatusPengiriman)
        for nomor, status in enumerate(semua, 1):
            print(f"{nomor}. {status.name}")
        while True:
            nomor = tanya_angka("Nomor status baru: ", int)
            if 1 <= nomor <= len(semua):
                return semua[nomor - 1]
            print("Nomor tidak ada di daftar.")

    def _lacak(self):
        print("\n-- Lacak paket --")
        paket, riwayat = self._tracking.lacak(input("Resi: "))
        print(format_paket(paket))
        print("Riwayat:")
        print(format_daftar(riwayat))

    def _rekap(self):
        print("\n-- Rekap per status --")
        print(format_daftar(self._laporan.rekap_per_status()))
        print("\n-- Rekap per layanan --")
        print(format_daftar(self._laporan.rekap_per_layanan()))

    def _daftar(self):
        print("\n-- Daftar semua paket --")
        print(format_daftar(self._tracking.semua_paket()))
