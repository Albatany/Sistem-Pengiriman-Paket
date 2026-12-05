"""Layar awal dan login. Setelah login, menu dipilih sesuai peran akun."""
from pengiriman.exceptions import PengirimanError
from pengiriman.ui.masukan import tanya, tanya_sandi
from pengiriman.ui.menu import MenuAdmin, MenuPengirim
from pengiriman.ui.tampilan import daftar_pilihan, pesan_gagal, pesan_info, tampilkan_layar, tunggu_enter

# Peran baru cukup ditambahkan di sini bersama class menunya; alur login tidak berubah.
MENU_PERAN = {"admin": MenuAdmin, "pengirim": MenuPengirim}


class AplikasiCLI:
    """Lingkaran layar awal: masuk atau keluar. Ctrl+C dan Ctrl+D menutup aplikasi dengan rapi."""

    def __init__(self, auth_service, pengiriman_service, tracking_service, laporan_service):
        self._auth = auth_service
        self._pengiriman = pengiriman_service
        self._tracking = tracking_service
        self._laporan = laporan_service

    def jalankan(self):
        try:
            while True:
                tampilkan_layar("Selamat datang")
                daftar_pilihan([("1", "Masuk"), ("0", "Keluar aplikasi")])
                pilihan = input("  Pilih menu: ").strip()
                if pilihan == "0":
                    break
                if pilihan == "1":
                    self._masuk()
                else:
                    pesan_gagal("Menu tidak dikenal.")
                    tunggu_enter()
        except (KeyboardInterrupt, EOFError):
            print()   # pindah baris setelah ^C atau ^D
        print()
        pesan_info("Sampai jumpa.")

    def _masuk(self):
        tampilkan_layar("Masuk")
        username = tanya("Username")
        sandi = tanya_sandi("Kata sandi")
        try:
            akun = self._auth.login(username, sandi)
        except PengirimanError as e:   # LoginGagalError, atau PenyimpananError jika akun.csv rusak
            print()
            pesan_gagal(str(e))
            tunggu_enter()
            return
        # polimorfisme: menu yang dibuat mengikuti peran akun, tetapi cara menjalankannya sama
        MENU_PERAN[akun.PERAN](akun, self._pengiriman, self._tracking, self._laporan).jalankan()
