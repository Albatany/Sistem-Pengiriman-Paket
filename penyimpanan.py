"""Membaca dan menulis data ke berkas CSV."""
import csv
import os
from abc import ABC, abstractmethod
from datetime import datetime

from model import (Kontak, Paket, PaketTidakDitemukanError, PenyimpananError, RiwayatStatus,
                   ValidasiError)


# [MATERI] Abstract Class and Interface: PenyimpananCSV tidak bisa dibuat langsung, subclass wajib mengisi ubah_ke_objek.
class PenyimpananCSV(ABC):
    """Kerangka baca-tulis satu berkas CSV. Subclass hanya menentukan cara membuat objek dari satu baris."""

    def __init__(self, jalur, kolom):
        self._jalur = jalur
        self._kolom = kolom
        if not jalur.exists():
            jalur.parent.mkdir(parents=True, exist_ok=True)
            self.simpan_semua([])   # berkas baru langsung berisi header

    @abstractmethod
    def ubah_ke_objek(self, baris):
        """Ubah satu dict baris CSV menjadi objek. Diisi subclass."""

    # [MATERI] Template Method and Exception Handling: langkah baca tetap di sini; baris rusak jadi PenyimpananError.
    def muat_semua(self):
        """Baca seluruh berkas. Baris rusak dilaporkan dengan nama berkas dan nomor barisnya."""
        hasil = []
        try:
            with open(self._jalur, encoding="utf-8", newline="") as berkas:
                pembaca = csv.DictReader(berkas)
                for baris in pembaca:
                    try:
                        hasil.append(self.ubah_ke_objek(baris))
                    except (KeyError, TypeError, ValueError, ValidasiError) as e:
                        raise PenyimpananError(f"{self._jalur.name} baris {pembaca.line_num} rusak: {e}") from e
        except (OSError, UnicodeError, csv.Error) as e:
            raise PenyimpananError(f"Gagal membaca {self._jalur.name}: {e}") from e
        return hasil

    def simpan_semua(self, daftar):
        """Tulis ulang seluruh berkas lewat berkas sementara, lalu tukar sekaligus dengan os.replace."""
        sementara = self._jalur.with_suffix(".tmp")
        try:
            with open(sementara, "w", encoding="utf-8", newline="") as berkas:
                penulis = csv.DictWriter(berkas, fieldnames=self._kolom)
                penulis.writeheader()
                for objek in daftar:
                    penulis.writerow(objek.ke_baris())
            os.replace(sementara, self._jalur)
        except OSError as e:
            raise PenyimpananError(f"Gagal menulis {self._jalur.name}: {e}") from e
        finally:
            sementara.unlink(missing_ok=True)   # tidak ada sisa berkas .tmp walau penulisan gagal


# [MATERI] Inheritance and Hierarchy Class: PaketCSV dan RiwayatCSV turun dari PenyimpananCSV.
class PaketCSV(PenyimpananCSV):
    """Satu baris paket.csv = satu objek Paket."""

    def __init__(self, jalur):
        super().__init__(jalur, Paket.KOLOM)

    def ubah_ke_objek(self, baris):
        pengirim = Kontak(baris["pengirim_nama"], baris["pengirim_telepon"], baris["pengirim_alamat"])
        penerima = Kontak(baris["penerima_nama"], baris["penerima_telepon"], baris["penerima_alamat"])
        return Paket(baris["resi"], pengirim, penerima, baris["deskripsi"], float(baris["berat_kg"]),
                     int(baris["nilai_barang"]), baris["kode_layanan"],
                     datetime.fromisoformat(baris["dibuat_pada"]), int(baris["biaya"]), baris["status"],
                     datetime.fromisoformat(baris["diperbarui_pada"]))

    def cari(self, resi):
        """Paket dengan resi ini. Huruf kecil dan spasi di tepi diabaikan."""
        resi = resi.strip().upper()
        # shortcut: membaca seluruh berkas setiap pencarian, cukup untuk ribuan paket; pakai database jika data jauh lebih besar.
        for paket in self.muat_semua():
            if paket.resi == resi:
                return paket
        raise PaketTidakDitemukanError(f"Paket dengan resi '{resi}' tidak ditemukan.")

    def simpan(self, paket):
        """Ganti paket yang resinya sama, atau tambahkan di akhir jika paket baru."""
        semua = self.muat_semua()
        daftar_resi = [p.resi for p in semua]
        if paket.resi in daftar_resi:
            semua[daftar_resi.index(paket.resi)] = paket
        else:
            semua.append(paket)
        self.simpan_semua(semua)


class RiwayatCSV(PenyimpananCSV):
    """Satu baris riwayat_status.csv = satu objek RiwayatStatus. Satu paket bisa punya banyak baris."""

    def __init__(self, jalur):
        super().__init__(jalur, RiwayatStatus.KOLOM)

    def ubah_ke_objek(self, baris):
        return RiwayatStatus(baris["resi"], baris["status"], datetime.fromisoformat(baris["waktu"]),
                             baris["keterangan"])

    def tambah(self, riwayat):
        """Tambahkan satu baris riwayat di akhir berkas."""
        # shortcut: menulis ulang seluruh berkas setiap tambah; ganti ke mode append jika riwayat sudah puluhan ribu baris.
        self.simpan_semua(self.muat_semua() + [riwayat])

    def untuk_resi(self, resi):
        """Semua riwayat satu paket, urut seperti di berkas (paling lama lebih dulu)."""
        return [r for r in self.muat_semua() if r.resi == resi]
