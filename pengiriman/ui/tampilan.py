import os
import sys
import textwrap

from pengiriman.layanan.jenis import semua_layanan
from pengiriman.models.status import LABEL_STATUS

LEBAR = 76
BANNER = "Sistem Pengiriman Paket by Kelompok 5"


def rupiah(nilai):
    return "Rp " + f"{nilai:,}".replace(",", ".")


def bersihkan_layar():
    if sys.stdout.isatty():
        os.system("cls" if os.name == "nt" else "clear")


def tampilkan_layar(judul_layar, akun=None):
    bersihkan_layar()
    print(f"  {BANNER}")
    if akun is not None:
        print(f"  Masuk sebagai: {akun.nama} ({akun.PERAN.capitalize()})")
    print()
    print(f"  {judul_layar}")
    print()


def subjudul(teks):
    print()
    print(f"  {teks}")


def daftar_pilihan(pilihan):
    for nomor, label in pilihan:
        print(f"  {nomor}. {label}")
    print()


def _pesan(teks):
    print(textwrap.fill(teks, LEBAR, initial_indent="  ", subsequent_indent="  "))


def pesan_berhasil(teks):
    print()
    _pesan(f"Berhasil: {teks}")


def pesan_gagal(teks):
    _pesan(f"Gagal: {teks}")


def pesan_info(teks):
    _pesan(teks)


def tunggu_enter():
    input("\n  Tekan Enter untuk kembali...")


def tabel(kolom, baris, kanan=()):
    if not baris:
        print("  (tidak ada data)")
        return
    isi = [kolom] + [[str(sel) for sel in b] for b in baris]
    lebar = [max(len(b[i]) for b in isi) for i in range(len(kolom))]
    for b in isi:
        sel = [t.rjust(lebar[i]) if i in kanan else t.ljust(lebar[i]) for i, t in enumerate(b)]
        print("  " + "   ".join(sel).rstrip())


def tabel_layanan():
    tabel(["Kode", "Layanan", "Tarif dasar", "Per kg", "Berat maks", "Estimasi"],
          [(l.KODE, l.NAMA, rupiah(l.TARIF_DASAR), rupiah(l.TARIF_PER_KG), f"{l.BERAT_MAKS} kg", l.estimasi())
           for l in semua_layanan()], kanan=(2, 3, 4))


def tabel_paket(daftar, dengan_pengirim):
    kolom = ["Resi"] + (["Pengirim"] if dengan_pengirim else []) + ["Penerima", "Layanan", "Biaya", "Status"]
    baris = []
    for p in daftar:
        pengirim = [p.pengirim.nama] if dengan_pengirim else []
        baris.append([p.resi] + pengirim + [p.penerima.nama, p.kode_layanan, rupiah(p.biaya), p.status])
    tabel(kolom, baris, kanan=(4,) if dengan_pengirim else (3,))


def tampilkan_paket(paket):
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
