"""Interface untuk objek yang bisa disimpan sebagai satu baris CSV."""
from abc import ABC, abstractmethod


# [MATERI] 9. Abstract class and interface: interface murni, hanya berisi method abstrak tanpa data dan tanpa isi.
class Serializable(ABC):
    """Kontrak: ubah objek menjadi dict baris CSV, dan buat objek dari dict baris CSV."""

    @abstractmethod
    def ke_baris(self) -> dict:
        """Kembalikan dict {nama_kolom: nilai} untuk ditulis csv.DictWriter."""

    @classmethod
    @abstractmethod
    def dari_baris(cls, baris: dict):
        """Buat objek dari dict hasil csv.DictReader."""
