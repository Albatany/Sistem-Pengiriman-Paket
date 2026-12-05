import csv
import os
from abc import ABC, abstractmethod

from pengiriman.exceptions import PenyimpananError, ValidasiError


class CsvRepository(ABC):
    def __init__(self, jalur, kolom):
        self._jalur = jalur
        self._kolom = kolom
        if not jalur.exists():
            jalur.parent.mkdir(parents=True, exist_ok=True)
            self.simpan_semua([])

    @abstractmethod
    def _dari_baris(self, baris):
        pass

    def muat_semua(self) -> list:
        hasil = []
        try:
            with open(self._jalur, encoding="utf-8", newline="") as berkas:
                pembaca = csv.DictReader(berkas)
                for baris in pembaca:
                    try:
                        hasil.append(self._dari_baris(baris))
                    except (KeyError, TypeError, ValueError, ValidasiError) as e:
                        raise PenyimpananError(f"{self._jalur.name} baris {pembaca.line_num} rusak: {e}") from e
        except (OSError, UnicodeError, csv.Error) as e:
            raise PenyimpananError(f"Gagal membaca {self._jalur.name}: {e}") from e
        return hasil

    def simpan_semua(self, daftar):
        # tulis ke berkas sementara dulu, supaya CSV lama tidak rusak jika penulisan gagal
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
            sementara.unlink(missing_ok=True)
