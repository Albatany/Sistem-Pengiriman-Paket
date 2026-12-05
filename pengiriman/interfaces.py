"""Interface untuk objek yang bisa disimpan sebagai satu baris CSV."""
from abc import ABC, abstractmethod


class Serializable(ABC):
    """Kontrak: objek bisa diubah menjadi satu baris CSV. Dipakai Akun, Paket, dan RiwayatStatus."""

    @abstractmethod
    def ke_baris(self) -> dict:
        """Kembalikan dict {nama_kolom: nilai} untuk ditulis ke CSV."""
