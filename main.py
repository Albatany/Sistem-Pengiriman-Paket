"""Titik masuk aplikasi: merangkai repo, service, dan CLI, lalu menjalankan menu."""
from pathlib import Path

from pengiriman.exceptions import PengirimanError
from pengiriman.services.laporan_service import LaporanService
from pengiriman.services.pengiriman_service import PengirimanService
from pengiriman.services.tracking_service import TrackingService
from pengiriman.storage.paket_repo import PaketRepository
from pengiriman.storage.riwayat_repo import RiwayatRepository
from pengiriman.ui.cli import AplikasiCLI

# dihitung dari lokasi main.py, jadi aplikasi bisa dijalankan dari folder mana pun
FOLDER_DATA = Path(__file__).resolve().parent / "data"


def main():
    try:
        paket_repo = PaketRepository(FOLDER_DATA / "paket.csv")
        riwayat_repo = RiwayatRepository(FOLDER_DATA / "riwayat_status.csv")
    except PengirimanError as e:
        print(f"GAGAL: {e}")
        return
    AplikasiCLI(
        PengirimanService(paket_repo, riwayat_repo),
        TrackingService(paket_repo, riwayat_repo),
        LaporanService(paket_repo),
    ).jalankan()


if __name__ == "__main__":
    main()
