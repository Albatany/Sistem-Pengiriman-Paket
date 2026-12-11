# Sistem Pengiriman Paket

Aplikasi CLI pengiriman paket dengan satu form masuk untuk dua peran, Pengguna dan Admin. Orang yang belum punya akun harus mendaftar lebih dulu, dan akun baru selalu berperan Pengguna. Admin bisa menjadikan akun lain sebagai Admin. Data disimpan di berkas CSV, jadi tetap ada setelah aplikasi ditutup.

Proyek akhir mata kuliah Pemrograman Berbasis Objek, Kelompok 5, studi kasus 5 (Pengiriman Paket).

## Fitur

| Peran | Fitur |
|---|---|
| Belum punya akun | Daftar akun baru (username, kata sandi, nama, telepon, alamat) |
| Pengguna | Kirim paket baru (biaya dan resi otomatis), cek ongkos kirim ketiga layanan, lihat paket saya, lacak paket milik sendiri |
| Admin | Lihat semua paket, perbarui status paket sesuai aturan, lacak paket apa saja, rekap jumlah paket dan biaya, kelola peran akun |

Setelah username dan kata sandi cocok, kolom `peran` di `data/akun.csv` menentukan menu yang dibuka. Admin tidak bisa mengubah peran akunnya sendiri, jadi selalu ada minimal satu admin. Setiap menu selesai, aplikasi menunggu Enter lalu membersihkan layar. Input yang salah ditolak dan ditanyakan ulang tanpa menghentikan program.

## Akun awal

Data awal hanya berisi satu akun admin. Belum ada akun pengguna dan belum ada paket.

| Peran | Username | Kata sandi |
|---|---|---|
| Admin | `admin` | `admin123` |

Kata sandi disimpan di `data/akun.csv` sebagai hash SHA-256, jadi teks aslinya tidak pernah tersimpan.

## Menjalankan

Butuh Python 3.10 atau lebih baru (diuji di Python 3.13.5). Hanya memakai standard library, jadi tidak ada paket yang perlu dipasang.

```
python3 main.py              # Linux atau macOS
python main.py               # Windows
```

Untuk mengulang demo dari data awal, kembalikan folder `data/` dengan `git checkout -- data/`.

## Struktur folder

```
Sistem-Pengiriman-Paket/
├── main.py              titik masuk: membuat repository dan service, lalu menjalankan layar awal
├── data/                berkas CSV: akun.csv, paket.csv, riwayat_status.csv
├── pengiriman/          package kode aplikasi
│   ├── exceptions.py    semua jenis kesalahan aplikasi (turunan PengirimanError)
│   ├── interfaces.py    interface Serializable untuk objek yang disimpan ke CSV
│   ├── models/          class data dan aturannya: akun, kontak, paket, status
│   ├── layanan/         jenis layanan pengiriman dan rumus biayanya
│   ├── storage/         baca-tulis CSV, satu repository untuk satu berkas
│   ├── services/        alur proses: akun, pengiriman, pelacakan, rekap
│   └── ui/              tampilan terminal, input, layar awal, dan menu per peran
└── class-diagram.png    class diagram yang sesuai dengan kode
```

Arah ketergantungan satu arah: `ui` memakai `services`, `services` memakai `storage`, `layanan`, dan `models`, sedangkan `models` tidak memakai folder lain. `main.py` yang merangkai semuanya.

## Prinsip SOLID di kode

| Prinsip | Contoh |
|---|---|
| Single responsibility | `Paket` hanya menjaga data paket, `Layanan` hanya menghitung tarif, repository hanya membaca dan menulis CSV, menu hanya bertanya dan mencetak |
| Open/closed | Layanan baru cukup satu class di `layanan/jenis.py` dan satu baris di `DAFTAR_LAYANAN`. Peran baru cukup satu class akun dan satu baris di `DAFTAR_PERAN`, ditambah satu class menu dan satu baris di `MENU_PERAN` |
| Liskov substitution | `Admin` dan `Pengguna` bisa dipakai di mana pun `Akun` diminta, misalnya `TrackingService.daftar_paket(akun)` |
| Interface segregation | `Serializable` hanya berisi `ke_baris()`, dan `Layanan.hitung_biaya` hanya menerima berat dan nilai barang |
| Dependency inversion | Service menerima repository lewat constructor dari `main.py`, jadi tempat penyimpanan bisa diganti tanpa mengubah service |

## Data CSV

- `akun.csv`: username, hash kata sandi, peran (`admin` atau `pengguna`), nama, telepon, alamat.
- `paket.csv`: satu baris per paket, termasuk kolom `pemilik` (username pembuat paket) dan `status`.
- `riwayat_status.csv`: satu baris per perubahan status. Terhubung ke `paket.csv` lewat kolom `resi`.

## Tarif

| Layanan | Kode | Tarif dasar | Per kg | Berat maks. | Estimasi | Biaya tambahan |
|---|---|---|---|---|---|---|
| Reguler | REG | Rp 8.000 | Rp 3.000 | 30 kg | 3 sampai 5 hari | tidak ada |
| Express | EXP | Rp 15.000 | Rp 5.000 | 20 kg | 1 sampai 2 hari | asuransi 0,5% dari nilai barang |
| Same Day | SDY | Rp 25.000 | Rp 8.000 | 5 kg | hari yang sama | asuransi 0,5% ditambah biaya prioritas Rp 10.000 |

Biaya = tarif dasar + (berat dibulatkan ke atas) x tarif per kg + biaya tambahan.

## Class diagram

![Class diagram](class-diagram.png)

## Anggota

| Nama | NIM | Bagian kode |
|---|---|---|
| Measya Shafila Veliandri | F1E325036 | `models/paket.py` |
| Sartika | F1E325039 | `exceptions.py`, `interfaces.py`, `models/kontak.py`, `models/status.py`, `ui/tampilan.py` |
| Muhammad Aziz Syah Dani | F1E325063 | `models/akun.py`, `layanan/`, `storage/`, `services/`, `ui/masukan.py`, `ui/menu.py`, `ui/cli.py`, `main.py`, data awal |
