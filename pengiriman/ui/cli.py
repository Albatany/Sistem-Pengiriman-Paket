from pengiriman.exceptions import PengirimanError, ValidasiError
from pengiriman.models.akun import cek_sandi
from pengiriman.models.kontak import cek_telepon
from pengiriman.ui.masukan import tanya, tanya_sampai_valid, tanya_sandi, tanya_wajib
from pengiriman.ui.menu import MenuAdmin, MenuPengguna
from pengiriman.ui.tampilan import (daftar_pilihan, pesan_berhasil, pesan_gagal, pesan_info, tampilkan_layar,
                                    tunggu_enter)

MENU_PERAN = {"admin": MenuAdmin, "pengguna": MenuPengguna}


class AplikasiCLI:
    def __init__(self, akun_service, pengiriman_service, tracking_service, laporan_service):
        self._akun_service = akun_service
        self._pengiriman = pengiriman_service
        self._tracking = tracking_service
        self._laporan = laporan_service

    def jalankan(self):
        pilihan = {"1": ("Masuk", self._masuk), "2": ("Daftar akun baru", self._daftar)}
        try:
            while True:
                tampilkan_layar("Selamat datang")
                daftar_pilihan([(nomor, label) for nomor, (label, _) in pilihan.items()] + [("0", "Keluar aplikasi")])
                nomor = input("  Pilih menu: ").strip()
                if nomor == "0":
                    break
                if nomor not in pilihan:
                    pesan_gagal("Menu tidak dikenal.")
                    tunggu_enter()
                    continue
                try:
                    pilihan[nomor][1]()
                except PengirimanError as e:
                    print()
                    pesan_gagal(str(e))
                    tunggu_enter()
        except (KeyboardInterrupt, EOFError):
            print()
        print()
        pesan_info("Sampai jumpa.")

    def _masuk(self):
        tampilkan_layar("Masuk")
        pesan_info("Kosongkan username lalu tekan Enter untuk kembali.")
        print()
        username = tanya("Username")
        if not username.strip():
            return
        akun = self._akun_service.login(username, tanya_sandi("Kata sandi"))
        # peran akun menentukan menu yang dibuka
        menu = MENU_PERAN[akun.PERAN]
        menu(akun, self._akun_service, self._pengiriman, self._tracking, self._laporan).jalankan()

    def _daftar(self):
        tampilkan_layar("Daftar akun baru")
        pesan_info("Kosongkan username lalu tekan Enter untuk kembali.")
        print()
        while True:
            username = tanya("Username")
            if not username.strip():
                return
            try:
                username = self._akun_service.cek_username_baru(username)
                break
            except ValidasiError as e:
                pesan_gagal(f"{e} Coba lagi.")
        sandi = self._tanya_sandi_baru()
        data_kontak = (tanya_wajib("Nama lengkap"), tanya_sampai_valid("Telepon", cek_telepon), tanya_wajib("Alamat"))
        akun = self._akun_service.daftar(username, sandi, data_kontak)
        pesan_berhasil(f"Akun '{akun.username}' terdaftar sebagai {akun.PERAN.capitalize()}. Silakan masuk.")
        tunggu_enter()

    def _tanya_sandi_baru(self):
        while True:
            try:
                sandi = cek_sandi(tanya_sandi("Kata sandi"))
            except ValidasiError as e:
                pesan_gagal(f"{e} Coba lagi.")
                continue
            if tanya_sandi("Ulangi kata sandi") == sandi:
                return sandi
            pesan_gagal("Kata sandi tidak sama. Coba lagi.")
