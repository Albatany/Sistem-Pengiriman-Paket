from abc import ABC, abstractmethod

from pengiriman.exceptions import PengirimanError
from pengiriman.layanan.jenis import buat_layanan
from pengiriman.models.akun import DAFTAR_PERAN
from pengiriman.models.kontak import cek_telepon
from pengiriman.models.status import LABEL_STATUS, TRANSISI_SAH
from pengiriman.ui.masukan import (LEBAR_LABEL, baca_berat, baca_nilai_barang, tanya, tanya_nomor,
                                   tanya_sampai_valid, tanya_wajib)
from pengiriman.ui.tampilan import (daftar_pilihan, pesan_berhasil, pesan_gagal, pesan_info, rupiah, subjudul,
                                    tabel, tabel_layanan, tabel_paket, tabel_riwayat, tampilkan_layar,
                                    tampilkan_paket, tunggu_enter)


class MenuDasar(ABC):
    JUDUL = ""

    def __init__(self, akun, akun_service, pengiriman_service, tracking_service, laporan_service):
        self._akun = akun
        self._akun_service = akun_service
        self._pengiriman = pengiriman_service
        self._tracking = tracking_service
        self._laporan = laporan_service

    @abstractmethod
    def pilihan(self) -> dict:
        pass

    def jalankan(self):
        pilihan = self.pilihan()
        while True:
            tampilkan_layar(self.JUDUL, self._akun)
            daftar = [(nomor, label) for nomor, (label, _) in pilihan.items()]
            daftar_pilihan(daftar + [("0", "Keluar akun")])
            nomor = input("  Pilih menu: ").strip()
            if nomor == "0":
                return
            if nomor not in pilihan:
                pesan_gagal("Menu tidak dikenal.")
                tunggu_enter()
                continue
            label, aksi = pilihan[nomor]
            tampilkan_layar(label, self._akun)
            try:
                aksi()
            except PengirimanError as e:
                print()
                pesan_gagal(str(e))
            tunggu_enter()

    def _lacak(self):
        paket, riwayat = self._tracking.lacak(tanya_wajib("Resi"), self._akun)
        print()
        tampilkan_paket(paket)
        tabel_riwayat(riwayat)


class MenuPengguna(MenuDasar):
    JUDUL = "Menu Pengguna"

    def pilihan(self):
        return {"1": ("Kirim paket baru", self._kirim_paket), "2": ("Cek ongkos kirim", self._cek_ongkir),
                "3": ("Paket saya", self._paket_saya), "4": ("Lacak paket", self._lacak)}

    def _kirim_paket(self):
        kontak = self._akun.kontak
        pesan_info(f"Data pengirim diambil dari akun: {kontak.nama} ({kontak.telepon}), {kontak.alamat}")
        print()
        penerima = (tanya_wajib("Nama penerima"), tanya_sampai_valid("Telepon penerima", cek_telepon),
                    tanya_wajib("Alamat penerima"))
        deskripsi = tanya_wajib("Deskripsi barang")
        subjudul("Pilih layanan")
        tabel_layanan()
        kode = tanya_sampai_valid("Kode layanan", buat_layanan).KODE
        berat = tanya_sampai_valid("Berat (kg)", baca_berat)
        nilai = tanya_sampai_valid("Nilai barang (Rp)", baca_nilai_barang)
        paket, estimasi = self._pengiriman.buat_pengiriman(self._akun, penerima, deskripsi, berat, nilai, kode)
        pesan_berhasil(f"Pengiriman tersimpan dengan resi {paket.resi}.")
        print()
        tampilkan_paket(paket)
        print(f"  {'Estimasi':<12}: {estimasi}")

    def _cek_ongkir(self):
        berat = tanya_sampai_valid("Berat (kg)", baca_berat)
        nilai = tanya_sampai_valid("Nilai barang (Rp)", baca_nilai_barang)
        baris = []
        for layanan, biaya in self._pengiriman.cek_ongkir(berat, nilai):
            teks_biaya = rupiah(biaya) if biaya is not None else f"melebihi batas {layanan.BERAT_MAKS} kg"
            baris.append((layanan.KODE, layanan.NAMA, layanan.estimasi(), teks_biaya))
        subjudul(f"Ongkos kirim untuk {berat} kg, nilai barang {rupiah(nilai)}")
        tabel(["Kode", "Layanan", "Estimasi", "Biaya"], baris, kanan=(3,))

    def _paket_saya(self):
        tabel_paket(self._tracking.daftar_paket(self._akun), dengan_pengirim=False)


class MenuAdmin(MenuDasar):
    JUDUL = "Menu Admin"

    def pilihan(self):
        return {"1": ("Semua paket", self._semua_paket), "2": ("Perbarui status paket", self._perbarui_status),
                "3": ("Lacak paket", self._lacak), "4": ("Rekap pengiriman", self._rekap),
                "5": ("Kelola akun", self._kelola_akun)}

    def _semua_paket(self):
        tabel_paket(self._tracking.daftar_paket(self._akun), dengan_pengirim=True)

    def _perbarui_status(self):
        resi = tanya_wajib("Resi")
        paket, _ = self._tracking.lacak(resi, self._akun)
        sah = ", ".join(TRANSISI_SAH[paket.status]) or "tidak ada (status akhir)"
        print()
        print(f"  {'Status sekarang':<{LEBAR_LABEL}}: {paket.status}")
        print(f"  {'Status sah berikutnya':<{LEBAR_LABEL}}: {sah}")
        # semua status ditampilkan, bukan hanya yang sah, supaya penolakan transisi bisa didemokan
        semua = list(TRANSISI_SAH)
        subjudul("Daftar status")
        tabel(["No", "Status", "Keterangan bawaan"],
              [(nomor, status, LABEL_STATUS[status]) for nomor, status in enumerate(semua, 1)], kanan=(0,))
        nomor = tanya_nomor("Nomor status baru", len(semua))
        keterangan = tanya("Keterangan (opsional)").strip()
        riwayat = self._tracking.perbarui_status(resi, semua[nomor - 1], keterangan)
        pesan_berhasil(f"Status {paket.resi} sekarang {riwayat.status}: {riwayat.keterangan}")

    def _rekap(self):
        for judul, berdasarkan in (("Rekap per status", "status"), ("Rekap per layanan", "layanan")):
            subjudul(judul)
            tabel([berdasarkan.capitalize(), "Jumlah", "Total biaya"],
                  [(label, f"{jumlah} paket", rupiah(total)) for label, jumlah, total in self._laporan.rekap(berdasarkan)],
                  kanan=(1, 2))
        jumlah, total = self._laporan.total()
        print(f"\n  Total: {jumlah} paket, {rupiah(total)}")

    def _kelola_akun(self):
        tabel(["Username", "Nama", "Telepon", "Peran"],
              [(a.username, a.nama, a.kontak.telepon, a.PERAN.capitalize()) for a in self._akun_service.semua_akun()])
        print()
        pesan_info("Kosongkan username lalu tekan Enter untuk kembali.")
        username = tanya("Username yang diubah")
        if not username.strip():
            return
        akun = self._akun_service.cari(username)
        semua_peran = list(DAFTAR_PERAN)
        print(f"  {'Peran sekarang':<{LEBAR_LABEL}}: {akun.PERAN.capitalize()}")
        subjudul("Pilih peran baru")
        daftar_pilihan([(str(nomor), peran.capitalize()) for nomor, peran in enumerate(semua_peran, 1)])
        nomor = tanya_nomor("Nomor peran baru", len(semua_peran))
        akun_baru = self._akun_service.ubah_peran(self._akun, akun.username, semua_peran[nomor - 1])
        pesan_berhasil(f"Akun '{akun_baru.username}' sekarang berperan {akun_baru.PERAN.capitalize()}.")
