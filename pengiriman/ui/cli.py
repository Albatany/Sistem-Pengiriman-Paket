from pengiriman.exceptions import PengirimanError
from pengiriman.ui.masukan import tanya, tanya_sandi
from pengiriman.ui.menu import MenuAdmin, MenuPengirim
from pengiriman.ui.tampilan import daftar_pilihan, pesan_gagal, pesan_info, tampilkan_layar, tunggu_enter

MENU_PERAN = {"admin": MenuAdmin, "pengirim": MenuPengirim}


class AplikasiCLI:
    def __init__(self, auth_service, pengiriman_service, tracking_service, laporan_service):
        self._auth = auth_service
        self._pengiriman = pengiriman_service
        self._tracking = tracking_service
        self._laporan = laporan_service

    def jalankan(self):
        pilihan_peran = {str(nomor): peran for nomor, peran in enumerate(MENU_PERAN, 1)}
        try:
            while True:
                tampilkan_layar("Selamat datang")
                daftar = [(nomor, f"Masuk sebagai {peran.capitalize()}") for nomor, peran in pilihan_peran.items()]
                daftar_pilihan(daftar + [("0", "Keluar aplikasi")])
                pilihan = input("  Pilih menu: ").strip()
                if pilihan == "0":
                    break
                if pilihan in pilihan_peran:
                    self._masuk(pilihan_peran[pilihan])
                else:
                    pesan_gagal("Menu tidak dikenal.")
                    tunggu_enter()
        except (KeyboardInterrupt, EOFError):
            print()
        print()
        pesan_info("Sampai jumpa.")

    def _masuk(self, peran):
        tampilkan_layar(f"Masuk sebagai {peran.capitalize()}")
        pesan_info("Kosongkan username lalu tekan Enter untuk kembali.")
        print()
        username = tanya("Username")
        if not username.strip():
            return
        sandi = tanya_sandi("Kata sandi")
        try:
            akun = self._auth.login(username, sandi)
        except PengirimanError as e:
            print()
            pesan_gagal(str(e))
            tunggu_enter()
            return
        if akun.PERAN != peran:
            print()
            pesan_gagal(f"Akun '{akun.username}' bukan akun {peran.capitalize()}. Kembali dan pilih peran yang sesuai.")
            tunggu_enter()
            return
        MENU_PERAN[akun.PERAN](akun, self._pengiriman, self._tracking, self._laporan).jalankan()
