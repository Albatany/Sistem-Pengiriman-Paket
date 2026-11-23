"""Kerangka repository: membaca dan menulis daftar objek ke satu berkas CSV."""
import csv
import os
from abc import ABC, abstractmethod

from pengiriman.exceptions import PenyimpananError, ValidasiError


# [MATERI] 9. Abstract class and interface: CsvRepository tidak bisa dibuat langsung, subclass wajib mengisi _dari_baris.
# [MATERI] 10. Template method and exception handling: langkah baca/tulis tetap, try/except/finally, dan raise ... from.
class CsvRepository(ABC):
    """Menyimpan objek Serializable ke satu berkas CSV. Subclass hanya menentukan class objeknya."""

    def __init__(self, jalur, kolom):
        self._jalur = jalur
        self._kolom = kolom
        if not jalur.exists():
            jalur.parent.mkdir(parents=True, exist_ok=True)
            self.simpan_semua([])   # berkas baru langsung berisi header

    @abstractmethod
    def _dari_baris(self, baris):
        """Ubah satu dict baris CSV menjadi objek. Diisi subclass."""

    def muat_semua(self) -> list:
        """Baca seluruh berkas. Baris rusak dilaporkan dengan nama berkas dan nomor barisnya."""
        hasil = []
        try:
            with open(self._jalur, encoding="utf-8", newline="") as berkas:
                pembaca = csv.DictReader(berkas)
                for baris in pembaca:
                    try:
                        hasil.append(self._dari_baris(baris))
                    except (KeyError, TypeError, ValueError, ValidasiError) as e:
                        raise PenyimpananError(
                            f"{self._jalur.name} baris {pembaca.line_num} rusak: {e!r}") from e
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
                penulis.writerows(objek.ke_baris() for objek in daftar)
            os.replace(sementara, self._jalur)
        except OSError as e:
            raise PenyimpananError(f"Gagal menulis {self._jalur.name}: {e}") from e
        finally:
            sementara.unlink(missing_ok=True)   # tidak ada sisa berkas .tmp walau penulisan gagal
