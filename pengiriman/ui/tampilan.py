"""Semua yang tampil di layar: banner, judul, tabel, pesan, dan detail paket. Tidak membaca input."""
import os
import sys
import textwrap

from pengiriman.layanan.jenis import semua_layanan
from pengiriman.models.status import LABEL_STATUS

LEBAR = 76
BANNER = "Sistem Pengiriman Paket by Kelompok 5"

# warna hanya dipakai di terminal sungguhan; saat keluaran dialihkan ke berkas, teksnya tetap bersih
WARNA_AKTIF = sys.stdout.isatty() and "NO_COLOR" not in os.environ
if WARNA_AKTIF and os.name == "nt":
    os.system("")   # menyalakan dukungan kode warna ANSI di konsol Windows 10 ke atas


def _bisa_ditampilkan(teks):
    try:
        teks.encode(sys.stdout.encoding or "ascii")
        return True
    except (UnicodeEncodeError, LookupError):
        return False


# karakter garis kotak dipakai jika terminal mendukung; jika tidak, diganti karakter ASCII biasa
if _bisa_ditampilkan("═─│┌┐└┘├┤┬┴┼"):
    GANDA, DATAR, TEGAK = "═", "─", "│"
    KIRI_ATAS, TENGAH_ATAS, KANAN_ATAS = "┌", "┬", "┐"
    KIRI_TENGAH, SILANG, KANAN_TENGAH = "├", "┼", "┤"
    KIRI_BAWAH, TENGAH_BAWAH, KANAN_BAWAH = "└", "┴", "┘"
else:
    GANDA, DATAR, TEGAK = "=", "-", "|"
    KIRI_ATAS = TENGAH_ATAS = KANAN_ATAS = KIRI_TENGAH = SILANG = KANAN_TENGAH = "+"
    KIRI_BAWAH = TENGAH_BAWAH = KANAN_BAWAH = "+"


def warna(teks, kode):
    """Bungkus teks dengan kode warna ANSI, misalnya 32 = hijau, 1;36 = cyan tebal."""
    return f"\033[{kode}m{teks}\033[0m" if WARNA_AKTIF else teks


def rupiah(nilai):
    """Format bilangan bulat menjadi teks rupiah, misalnya 23000 menjadi 'Rp 23.000'."""
    return "Rp " + f"{nilai:,}".replace(",", ".")


def bersihkan_layar():
    """Bersihkan layar supaya teks lama tidak menumpuk. Dilewati jika keluaran bukan terminal."""
    if sys.stdout.isatty():
        os.system("cls" if os.name == "nt" else "clear")


def tampilkan_layar(judul_layar, akun=None):
    """Kepala setiap layar: bersihkan layar, banner, nama akun yang sedang masuk, lalu judul."""
    bersihkan_layar()
    print(warna(GANDA * LEBAR, "36"))
    print(warna(BANNER.center(LEBAR), "1;36"))
    print(warna(GANDA * LEBAR, "36"))
    if akun is not None:
        print(warna(f" Masuk sebagai: {akun.nama} ({akun.PERAN.capitalize()})".rjust(LEBAR), "2"))
    print()
    print(warna(f" {judul_layar.upper()}", "1;33"))
    print(warna(" " + DATAR * (LEBAR - 1), "33"))


def subjudul(teks):
    print()
    print(warna(f" {teks}", "1"))


def daftar_pilihan(pilihan):
    """Cetak pilihan menu dari daftar (nomor, label)."""
    for nomor, label in pilihan:
        print(f"  {warna(f'[{nomor}]', '1;36')} {label}")
    print(warna(" " + DATAR * (LEBAR - 1), "33"))


def _pesan(label, kode, teks):
    """Pesan berlabel. Teks panjang dilipat supaya baris lanjutannya tetap sejajar setelah label."""
    baris = textwrap.wrap(teks, LEBAR - len(label) - 4) or [""]
    print(f"  {warna(label, kode)} {baris[0]}")
    for lanjutan in baris[1:]:
        print(" " * (len(label) + 3) + lanjutan)


def pesan_berhasil(teks):
    print()
    _pesan("[ OK ]", "1;32", teks)


def pesan_gagal(teks):
    _pesan("[GAGAL]", "1;31", teks)


def pesan_info(teks):
    _pesan("[INFO]", "1;36", teks)


def tunggu_enter():
    input(warna("\n  Tekan Enter untuk kembali...", "2"))


def tabel(kolom, baris, kanan=()):
    """Cetak tabel bergaris. kanan = nomor kolom yang rata kanan (misalnya angka dan rupiah)."""
    if not baris:
        print("  (tidak ada data)")
        return
    isi = [[str(sel) for sel in b] for b in baris]
    lebar = [max(len(kolom[i]), *(len(b[i]) for b in isi)) for i in range(len(kolom))]

    def garis(kiri, tengah, kanan_ujung):
        return "  " + kiri + tengah.join(DATAR * (w + 2) for w in lebar) + kanan_ujung

    def sel(teks, i):
        return teks.rjust(lebar[i]) if i in kanan else teks.ljust(lebar[i])

    print(garis(KIRI_ATAS, TENGAH_ATAS, KANAN_ATAS))
    print("  " + TEGAK + TEGAK.join(" " + warna(sel(k, i), "1") + " " for i, k in enumerate(kolom)) + TEGAK)
    print(garis(KIRI_TENGAH, SILANG, KANAN_TENGAH))
    for b in isi:
        print("  " + TEGAK + TEGAK.join(" " + sel(t, i) + " " for i, t in enumerate(b)) + TEGAK)
    print(garis(KIRI_BAWAH, TENGAH_BAWAH, KANAN_BAWAH))


def tabel_layanan():
    tabel(["Kode", "Layanan", "Tarif dasar", "Per kg", "Berat maks", "Estimasi"],
          [(l.KODE, l.NAMA, rupiah(l.TARIF_DASAR), rupiah(l.TARIF_PER_KG), f"{l.BERAT_MAKS} kg", l.estimasi())
           for l in semua_layanan()], kanan=(2, 3, 4))


def tabel_paket(daftar, dengan_pengirim):
    """Daftar paket dalam satu tabel. Kolom pengirim hanya perlu untuk admin; detail lain ada di menu lacak."""
    kolom = ["Resi"] + (["Pengirim"] if dengan_pengirim else []) + ["Penerima", "Layanan", "Biaya", "Status"]
    baris = []
    for p in daftar:
        pengirim = [p.pengirim.nama] if dengan_pengirim else []
        baris.append([p.resi] + pengirim + [p.penerima.nama, p.kode_layanan, rupiah(p.biaya), p.status])
    tabel(kolom, baris, kanan=(4,) if dengan_pengirim else (3,))


def tampilkan_paket(paket):
    """Detail satu paket."""
    detail = [
        ("Resi", paket.resi),
        ("Layanan", paket.kode_layanan),
        ("Pengirim", f"{paket.pengirim.nama} ({paket.pengirim.telepon}), {paket.pengirim.alamat}"),
        ("Penerima", f"{paket.penerima.nama} ({paket.penerima.telepon}), {paket.penerima.alamat}"),
        ("Barang", f"{paket.deskripsi}, {paket.berat_kg} kg, nilai {rupiah(paket.nilai_barang)}"),
        ("Biaya", rupiah(paket.biaya)),
        ("Status", f"{paket.status} ({LABEL_STATUS[paket.status]})"),
        ("Dibuat", f"{paket.dibuat_pada:%Y-%m-%d %H:%M}"),
        ("Diperbarui", f"{paket.diperbarui_pada:%Y-%m-%d %H:%M}"),
    ]
    for label, nilai in detail:
        print(f"  {label:<12}: {nilai}")


def tabel_riwayat(riwayat):
    subjudul("Riwayat status")
    tabel(["Waktu", "Status", "Keterangan"],
          [(f"{r.waktu:%Y-%m-%d %H:%M}", r.status, r.keterangan) for r in riwayat])
