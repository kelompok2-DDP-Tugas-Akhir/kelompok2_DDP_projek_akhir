"""
Modul logika inventaris stok toko - Mystok
Penyimpanan berbasis list/dictionary (tanpa SQLite) agar kompatibel dengan Streamlit Community Cloud.
"""

from datetime import datetime


def rupiah(nilai: float | int) -> str:
    """Format angka menjadi Rupiah."""
    return "Rp {:,.0f}".format(nilai).replace(",", ".")


def waktu_sekarang() -> str:
    """Ambil timestamp transaksi."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# =====================================================================
# MILIK RIEFKY (0110226016) - Validasi Input & Pencarian Rekursif
# =====================================================================
def validasi_input_stok(
    kode: str,
    nama: str,
    harga_beli: int,
    harga_jual: int,
    jumlah: int,
    stok_minimum: int = 5,
    cek_kode_unik: bool = False,
    daftar_produk: list | None = None,
) -> tuple[bool, str]:
    """Validasi input produk/transaksi; mengembalikan (valid, pesan)."""
    if not kode or not kode.strip():
        return False, "Kode barang wajib diisi."
    if not nama or not nama.strip():
        return False, "Nama barang wajib diisi."
    if harga_beli < 0 or harga_jual < 0:
        return False, "Harga beli dan harga jual tidak boleh negatif."
    if jumlah < 0:
        return False, "Jumlah/stok tidak boleh negatif."
    if stok_minimum < 0:
        return False, "Stok minimum tidak boleh negatif."

    if cek_kode_unik and daftar_produk is not None:
        kode_bersih = kode.strip().lower()
        for item in daftar_produk:
            if item.kode.lower() == kode_bersih:
                return False, f"Kode barang '{kode.strip()}' sudah terdaftar."

    return True, "Input valid."


def cari_produk_rekursif(
    daftar_produk: list,
    kata_kunci: str,
    indeks: int = 0,
    hasil: list | None = None,
) -> list:
    """Cari produk berdasarkan kode, nama, atau kategori secara rekursif."""
    if hasil is None:
        hasil = []

    if indeks >= len(daftar_produk):
        return hasil

    produk = daftar_produk[indeks]
    kunci = kata_kunci.strip().lower()
    kategori = getattr(produk, "kategori", "") or ""

    if (
        not kunci
        or kunci in produk.kode.lower()
        or kunci in produk.nama.lower()
        or kunci in kategori.lower()
    ):
        hasil.append(produk)

    return cari_produk_rekursif(daftar_produk, kata_kunci, indeks + 1, hasil)
