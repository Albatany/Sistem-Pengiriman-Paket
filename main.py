from pathlib import Path

from pengiriman.exceptions import PengirimanError
from pengiriman.services.auth_service import AuthService
from pengiriman.services.laporan_service import LaporanService
from pengiriman.services.pengiriman_service import PengirimanService
from pengiriman.services.tracking_service import TrackingService
from pengiriman.storage.akun_repo import AkunRepository
from pengiriman.storage.paket_repo import PaketRepository
from pengiriman.storage.riwayat_repo import RiwayatRepository
from pengiriman.ui.cli import AplikasiCLI

FOLDER_DATA = Path(__file__).resolve().parent / "data"


def main():
    try:
        akun_repo = AkunRepository(FOLDER_DATA / "akun.csv")
        paket_repo = PaketRepository(FOLDER_DATA / "paket.csv")
        riwayat_repo = RiwayatRepository(FOLDER_DATA / "riwayat_status.csv")
    except PengirimanError as e:
        print(f"GAGAL: {e}")
        return
    AplikasiCLI(
        AuthService(akun_repo),
        PengirimanService(paket_repo, riwayat_repo),
        TrackingService(paket_repo, riwayat_repo),
        LaporanService(paket_repo),
    ).jalankan()


if __name__ == "__main__":
    main()
