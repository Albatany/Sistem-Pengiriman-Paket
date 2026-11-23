"""Paket kiriman: data, validasi, dan satu-satunya jalan untuk mengubah status."""
import math
from datetime import datetime

from pengiriman.exceptions import TransisiStatusError, ValidasiError
from pengiriman.interfaces import Serializable
from pengiriman.models.kontak import Kontak, wajib_isi
from pengiriman.models.status import RiwayatStatus, StatusPengiriman
from pengiriman.utils import rupiah


# [MATERI] 1. Class definition and object creation: __init__, atribut kelas KOLOM, dan dari_baris sebagai konstruktor alternatif.
class Paket(Serializable):
    """Satu kiriman. Menjaga aturan data paket dan perubahan statusnya."""

    KOLOM = [
        "resi", "pengirim_nama", "pengirim_telepon", "pengirim_alamat",
        "penerima_nama", "penerima_telepon", "penerima_alamat", "deskripsi",
        "berat_kg", "nilai_barang", "kode_layanan", "biaya", "status",
        "dibuat_pada", "diperbarui_pada",
    ]

    def __init__(self, resi, pengirim, penerima, deskripsi, berat_kg, nilai_barang,
                 kode_layanan, dibuat_pada, biaya=0, status=StatusPengiriman.DITERIMA,
                 diperbarui_pada=None):
        # [MATERI] 7. Encapsulation: __resi dan __status privat (name mangling), _berat_kg dan kawan-kawan terlindung.
        self.__resi = resi
        self.__pengirim = pengirim
        self.__penerima = penerima
        self.deskripsi = deskripsi          # lewat setter, jadi ikut divalidasi
        self.berat_kg = berat_kg
        self.nilai_barang = nilai_barang
        self.__kode_layanan = kode_layanan
        self.__dibuat_pada = dibuat_pada
        self.__status = status
        self.__diperbarui_pada = diperbarui_pada or dibuat_pada
        self.tetapkan_biaya(biaya)

    @property
    def resi(self):
        return self.__resi

    @property
    def pengirim(self):
        return self.__pengirim

    @property
    def penerima(self):
        return self.__penerima

    @property
    def kode_layanan(self):
        return self.__kode_layanan

    @property
    def dibuat_pada(self):
        return self.__dibuat_pada

    @property
    def diperbarui_pada(self):
        return self.__diperbarui_pada

    @property
    def biaya(self):
        return self._biaya

    @property
    def status(self):
        return self.__status

    # [MATERI] 8. Encapsulation lanjutan: setter memvalidasi, sedangkan resi dan status tidak punya setter sama sekali.
    @property
    def deskripsi(self):
        return self._deskripsi

    @deskripsi.setter
    def deskripsi(self, nilai):
        self._deskripsi = wajib_isi(nilai, "Deskripsi")

    @property
    def berat_kg(self):
        return self._berat_kg

    @berat_kg.setter
    def berat_kg(self, nilai):
        # isfinite menolak nan dan inf yang lolos dari float()
        if not (math.isfinite(nilai) and nilai > 0):
            raise ValidasiError("Berat harus lebih dari 0 kg.")
        self._berat_kg = nilai

    @property
    def nilai_barang(self):
        return self._nilai_barang

    @nilai_barang.setter
    def nilai_barang(self, nilai):
        if nilai < 0:
            raise ValidasiError("Nilai barang tidak boleh negatif.")
        self._nilai_barang = nilai

    def tetapkan_biaya(self, biaya):
        """Simpan biaya hasil Layanan.hitung_biaya. Paket tidak menghitung tarif sendiri."""
        if biaya < 0:
            raise ValidasiError("Biaya tidak boleh negatif.")
        self._biaya = biaya

    def ubah_status(self, status_baru, keterangan, waktu) -> RiwayatStatus:
        """Satu-satunya jalan mengubah status. Mengembalikan baris riwayat untuk disimpan."""
        if not self.__status.bisa_ke(status_baru):
            sah = ", ".join(s.name for s in self.__status.tujuan_sah()) or "tidak ada (status akhir)"
            raise TransisiStatusError(
                f"Status {self.__status.name} tidak bisa diubah ke {status_baru.name}. "
                f"Status sah berikutnya: {sah}.")
        self.__status = status_baru
        self.__diperbarui_pada = waktu
        return RiwayatStatus(self.__resi, status_baru, waktu, keterangan)

    def ke_baris(self) -> dict:
        return {
            "resi": self.__resi,
            "pengirim_nama": self.__pengirim.nama,
            "pengirim_telepon": self.__pengirim.telepon,
            "pengirim_alamat": self.__pengirim.alamat,
            "penerima_nama": self.__penerima.nama,
            "penerima_telepon": self.__penerima.telepon,
            "penerima_alamat": self.__penerima.alamat,
            "deskripsi": self._deskripsi,
            "berat_kg": self._berat_kg,
            "nilai_barang": self._nilai_barang,
            "kode_layanan": self.__kode_layanan,
            "biaya": self._biaya,
            "status": self.__status.name,
            "dibuat_pada": self.__dibuat_pada.isoformat(timespec="seconds"),
            "diperbarui_pada": self.__diperbarui_pada.isoformat(timespec="seconds"),
        }

    @classmethod
    def dari_baris(cls, baris):
        return cls(
            baris["resi"],
            Kontak(baris["pengirim_nama"], baris["pengirim_telepon"], baris["pengirim_alamat"]),
            Kontak(baris["penerima_nama"], baris["penerima_telepon"], baris["penerima_alamat"]),
            baris["deskripsi"], float(baris["berat_kg"]), int(baris["nilai_barang"]),
            baris["kode_layanan"], datetime.fromisoformat(baris["dibuat_pada"]),
            int(baris["biaya"]), StatusPengiriman[baris["status"]],
            datetime.fromisoformat(baris["diperbarui_pada"]),
        )

    def ringkasan(self) -> str:
        return (f"{self.__resi}  {self.__kode_layanan}  {self._berat_kg:>5} kg  "
                f"{rupiah(self._biaya):>10}  {self.__status.name:<18} {self.__penerima.nama}")

    # [MATERI] 6. Polymorphism lanjutan: magic method membuat Paket bisa dibandingkan (==, <), diurutkan, dan dicetak.
    def __eq__(self, lain):
        if not isinstance(lain, Paket):
            return NotImplemented
        return self.__resi == lain.resi

    def __lt__(self, lain):
        # resi berisi nomor urut 4 digit, jadi urut resi = urut waktu dibuat
        return self.__resi < lain.resi

    def __str__(self):
        return f"{self.__resi} {self._deskripsi} ({self.__status.name})"

    def __repr__(self):
        return f"Paket(resi={self.__resi!r}, status={self.__status.name})"
