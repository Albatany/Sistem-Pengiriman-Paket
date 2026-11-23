# Pengiriman Paket

Aplikasi CLI untuk mencatat pengiriman paket: membuat pengiriman dengan biaya otomatis, memperbarui status sesuai aturan, melacak resi, dan merekap biaya. Data disimpan di dua berkas CSV, sehingga tetap ada setelah aplikasi ditutup.

Proyek akhir mata kuliah Pemrograman Berbasis Objek, studi kasus 5 (Pengiriman Paket).

## Fitur

- Buat pengiriman: data pengirim, penerima, barang, dan layanan. Biaya dihitung otomatis dan resi dibuat dengan format PKT + nomor urut 4 digit, misalnya PKT0007.
- Perbarui status: hanya perpindahan yang sah yang diterima, dan setiap perubahan dicatat sebagai riwayat. Urutan normalnya DITERIMA, DALAM_PERJALANAN, DALAM_PENGANTARAN, lalu TERKIRIM. Dari DALAM_PENGANTARAN paket bisa menjadi GAGAL_KIRIM, lalu kembali ke DALAM_PENGANTARAN atau berakhir DIRETUR.
- Lacak paket: data paket beserta seluruh riwayat statusnya.
- Rekap jumlah paket dan total biaya per status dan per layanan.
- Daftar semua paket.

## Prasyarat

Python 3.10 atau lebih baru. Aplikasi hanya memakai standard library, jadi tidak ada paket yang perlu dipasang.

## Menjalankan

Dari folder repo:

```
python3 main.py      # Linux atau macOS
python main.py       # Windows
```

Lokasi folder `data/` dihitung dari letak `main.py`, jadi perintah `python3 /jalur/ke/pengiriman-paket/main.py` dari folder lain juga memakai data yang sama.

## Contoh sesi

Keluaran asli saat melacak paket (input pengguna tercetak setelah tanda titik dua):

```
Pengiriman Paket by Kelompok 5
1. Buat pengiriman
2. Perbarui status
3. Lacak paket
4. Rekap
5. Daftar semua paket
0. Keluar
Pilih menu: 3

-- Lacak paket --
Resi: pkt0007
Resi         : PKT0007
Layanan      : REG
Pengirim     : Toko Kopi Senja (081299990001), Jl. Kopi No. 3, Kota Contoh
Penerima     : Laras Ayu (081299990002), Jl. Sawo No. 10, Kota Sampel
Barang       : Biji kopi, 4.2 kg, nilai Rp 150.000
Biaya        : Rp 23.000
Status       : DALAM_PERJALANAN
Dibuat       : 2026-11-21 05:52
Diperbarui   : 2026-11-21 05:52
Riwayat:
  1. 2026-11-21 05:52  DITERIMA           Paket diterima di gudang asal
  2. 2026-11-21 05:52  DALAM_PERJALANAN   Berangkat dari gudang Kota Contoh
```

## Menjalankan tes

Dari folder repo:

```
python3 -m unittest -v     # Linux atau macOS
python -m unittest -v      # Windows
```

Ada 50 tes di folder `tests/`. Tes yang menulis berkas memakai folder sementara, jadi isi `data/` tidak berubah.

## Struktur proyek

```
pengiriman-paket/
  main.py
  data/        paket.csv, riwayat_status.csv, contoh/
  docs/        class-diagram.mmd, class-diagram.png
  pengiriman/
    exceptions.py, interfaces.py, utils.py
    models/    status.py, kontak.py, paket.py
    layanan/   dasar.py, jenis.py, registri.py
    storage/   csv_repo.py, paket_repo.py, riwayat_repo.py
    services/  pengiriman_service.py, tracking_service.py, laporan_service.py
    ui/        tampilan.py, cli.py
  tests/       test_*.py (6 berkas)
```

## Data CSV

- `data/paket.csv`: satu baris per paket. Kolom: `resi, pengirim_nama, pengirim_telepon, pengirim_alamat, penerima_nama, penerima_telepon, penerima_alamat, deskripsi, berat_kg, nilai_barang, kode_layanan, biaya, status, dibuat_pada, diperbarui_pada`.
- `data/riwayat_status.csv`: satu baris per perubahan status. Kolom: `resi, waktu, status, keterangan`.
- Kedua berkas terhubung lewat kolom `resi` (satu paket, banyak riwayat). Uang berupa rupiah bulat, waktu berformat ISO 8601, status berupa nama Enum.

Data contoh berisi enam paket dengan semua status. Untuk mengulang demo, salin data awal dari `data/contoh/`:

```
cp data/contoh/*.csv data/                  # Linux atau macOS
copy data\contoh\*.csv data\                # Windows (Command Prompt)
```

## Tarif

| Layanan | Kode | Tarif dasar | Per kg | Berat maks. | Estimasi | Biaya tambahan |
|---|---|---|---|---|---|---|
| Reguler | REG | Rp 8.000 | Rp 3.000 | 30 kg | 3 sampai 5 hari | tidak ada |
| Express | EXP | Rp 15.000 | Rp 5.000 | 20 kg | 1 sampai 2 hari | asuransi 0,5% dari nilai barang |
| Same Day | SDY | Rp 25.000 | Rp 8.000 | 5 kg | hari yang sama | asuransi 0,5% ditambah biaya prioritas Rp 10.000 |

Biaya = tarif dasar + (berat dibulatkan ke atas) x tarif per kg + biaya tambahan. Contoh: Reguler 4,2 kg = Rp 23.000; Express 2,3 kg dengan nilai Rp 400.000 = Rp 32.000; Same Day 1 kg dengan nilai Rp 100.000 = Rp 43.500.

## Class diagram

```mermaid
classDiagram
    direction TB

    class Serializable {
        <<interface>>
        +ke_baris() dict
        +dari_baris(baris)$
    }
    class StatusPengiriman {
        <<enumeration>>
        DITERIMA
        DALAM_PERJALANAN
        DALAM_PENGANTARAN
        TERKIRIM
        GAGAL_KIRIM
        DIRETUR
        +tujuan_sah() list
        +bisa_ke(tujuan) bool
    }
    class RiwayatStatus {
        +KOLOM$
        -resi
        -status
        -waktu
        -keterangan
        +ke_baris() dict
        +dari_baris(baris)$
        +ringkasan() str
    }
    class Kontak {
        #nama
        #telepon
        #alamat
        +\_\_str\_\_() str
    }
    class Paket {
        +KOLOM$
        -resi
        -pengirim
        -penerima
        #deskripsi
        #berat_kg
        #nilai_barang
        -kode_layanan
        #biaya
        -status
        -dibuat_pada
        -diperbarui_pada
        +tetapkan_biaya(biaya)
        +ubah_status(status_baru, keterangan, waktu) RiwayatStatus
        +ke_baris() dict
        +dari_baris(baris)$
        +ringkasan() str
        +\_\_eq\_\_(lain) bool
        +\_\_lt\_\_(lain) bool
        +\_\_str\_\_() str
        +\_\_repr\_\_() str
    }

    class Layanan {
        <<abstract>>
        +KODE$
        +NAMA$
        +TARIF_DASAR$
        +TARIF_PER_KG$
        +BERAT_MAKS$
        +hitung_biaya(paket) int
        +biaya_tambahan(paket) int
        +estimasi() str*
        +ringkasan() str
    }
    class AsuransiMixin {
        +biaya_tambahan(paket) int
    }
    class LayananReguler {
        +estimasi() str
    }
    class LayananExpress {
        +estimasi() str
    }
    class LayananSameDay {
        +BIAYA_PRIORITAS$
        +biaya_tambahan(paket) int
        +estimasi() str
    }

    class CsvRepository {
        <<abstract>>
        #jalur
        #kolom
        +muat_semua() list
        +simpan_semua(daftar)
        #_dari_baris(baris)*
    }
    class PaketRepository {
        +cari(resi) Paket
        +simpan(paket)
    }
    class RiwayatRepository {
        +tambah(riwayat)
        +untuk_resi(resi) list
    }

    class PengirimanService {
        +buat_pengiriman(pengirim, penerima, deskripsi, berat_kg, nilai_barang, kode_layanan) tuple
    }
    class TrackingService {
        +perbarui_status(resi, status_baru, keterangan) RiwayatStatus
        +lacak(resi) tuple
        +semua_paket() list
    }
    class LaporanService {
        +rekap_per_status() list
        +rekap_per_layanan() list
    }
    class BarisRekap {
        -label
        -jumlah
        -total_biaya
        +ringkasan() str
    }
    class AplikasiCLI {
        +jalankan()
    }

    class PengirimanError
    class ValidasiError
    class PaketTidakDitemukanError
    class TransisiStatusError
    class PenyimpananError

    Serializable <|.. Paket
    Serializable <|.. RiwayatStatus
    Paket *-- "2" Kontak : pengirim, penerima
    Paket --> StatusPengiriman : status
    RiwayatStatus --> StatusPengiriman : status
    Paket ..> RiwayatStatus : ubah_status membuat

    Layanan <|-- LayananReguler
    Layanan <|-- LayananExpress
    AsuransiMixin <|-- LayananExpress
    LayananExpress <|-- LayananSameDay
    Layanan ..> Paket : hitung_biaya

    CsvRepository <|-- PaketRepository
    CsvRepository <|-- RiwayatRepository
    PaketRepository ..> Paket : baca/tulis
    RiwayatRepository ..> RiwayatStatus : baca/tulis

    PengirimanService o-- PaketRepository
    PengirimanService o-- RiwayatRepository
    PengirimanService ..> Layanan : buat_layanan
    TrackingService o-- PaketRepository
    TrackingService o-- RiwayatRepository
    LaporanService o-- PaketRepository : duck typing
    LaporanService ..> BarisRekap : membuat
    AplikasiCLI o-- PengirimanService
    AplikasiCLI o-- TrackingService
    AplikasiCLI o-- LaporanService

    PengirimanError <|-- ValidasiError
    PengirimanError <|-- PaketTidakDitemukanError
    PengirimanError <|-- TransisiStatusError
    PengirimanError <|-- PenyimpananError
```

Versi gambar: `docs/class-diagram.png`.

## Anggota dan pembagian modul

| No | Nama | NIM | Modul |
|---|---|---|---|
| 1 | Measya Shafila Veliandri | F1E325036 | `models/paket.py`, `tests/test_kontak_paket.py` |
| 2 | Sartika | F1E325039 | `exceptions.py`, `interfaces.py`, `models/status.py`, `models/kontak.py`, `ui/tampilan.py`, `tests/test_status.py`, `tests/test_tampilan.py` |
| 3 | Muhammad Aziz Syah Dani | F1E325063 | `layanan/`, `storage/`, `services/`, `ui/cli.py`, `utils.py`, `main.py`, data contoh, `docs/`, tes layanan, laporan, dan alur |
