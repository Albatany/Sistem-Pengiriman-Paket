"""Fungsi bantu kecil yang dipakai beberapa modul."""


def rupiah(nilai: int) -> str:
    """Format bilangan bulat menjadi teks rupiah, misalnya 23000 menjadi 'Rp 23.000'."""
    return "Rp " + f"{nilai:,}".replace(",", ".")
