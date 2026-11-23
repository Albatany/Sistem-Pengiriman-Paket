"""Fungsi pembentuk teks untuk layar CLI. Tidak membaca input dan tidak menyentuh berkas."""
from pengiriman.utils import rupiah


# [MATERI] 5. Duck typing: format_daftar tidak memeriksa tipe; objek apa pun yang punya ringkasan() bisa ditampilkan.
def format_daftar(items) -> str:
    """Daftar bernomor, satu baris per objek (Paket, RiwayatStatus, BarisRekap, Layanan, ...)."""
    if not items:
        return "  (tidak ada data)"
    return "\n".join(f"{nomor:>3}. {item.ringkasan()}" for nomor, item in enumerate(items, 1))


def format_paket(paket) -> str:
    """Detail satu paket dalam beberapa baris."""
    return "\n".join([
        f"Resi         : {paket.resi}",
        f"Layanan      : {paket.kode_layanan}",
        f"Pengirim     : {paket.pengirim}",
        f"Penerima     : {paket.penerima}",
        f"Barang       : {paket.deskripsi}, {paket.berat_kg} kg, nilai {rupiah(paket.nilai_barang)}",
        f"Biaya        : {rupiah(paket.biaya)}",
        f"Status       : {paket.status.name}",
        f"Dibuat       : {paket.dibuat_pada:%Y-%m-%d %H:%M}",
        f"Diperbarui   : {paket.diperbarui_pada:%Y-%m-%d %H:%M}",
    ])
