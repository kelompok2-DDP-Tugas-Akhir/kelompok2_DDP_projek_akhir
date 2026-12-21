import datetime


def rupiah(nilai: float | int) -> str:
    """Format angka menjadi Rupiah."""
    return "Rp {:,.0f}".format(nilai).replace(",", ".")


def waktu_sekarang() -> str:
    """Ambil timestamp transaksi."""
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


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

# =====================================================================
# MILIK ARIF (0110226067) - Class OOP, Tambah Produk & Transaksi Stok
# =====================================================================
class Produk:
    """Representasi barang di inventaris toko."""

    def __init__(
        self,
        kode: str,
        nama: str,
        kategori: str = "Umum",
        satuan: str = "pcs",
        harga_beli: int = 0,
        harga_jual: int = 0,
        stok: int = 0,
        stok_minimum: int = 5,
    ):
        self.kode = kode.strip()
        self.nama = nama.strip()
        self.kategori = (kategori or "Umum").strip()
        self.satuan = (satuan or "pcs").strip()
        self.harga_beli = int(harga_beli)
        self.harga_jual = int(harga_jual)
        self.stok = int(stok)
        self.stok_minimum = int(stok_minimum)

    def nilai_modal(self) -> int:
        return self.stok * self.harga_beli

    def nilai_jual(self) -> int:
        return self.stok * self.harga_jual

    def status_stok(self) -> str:
        if self.stok == 0:
            return "Habis"
        if self.stok <= self.stok_minimum:
            return "Menipis"
        return "Aman"

    def to_dict(self) -> dict:
        return {
            "kode": self.kode,
            "nama": self.nama,
            "kategori": self.kategori,
            "satuan": self.satuan,
            "harga_beli": self.harga_beli,
            "harga_jual": self.harga_jual,
            "stok": self.stok,
            "stok_minimum": self.stok_minimum,
            "tanggal_kedaluwarsa": "-",
            "status": self.status_stok(),
        }


class ProdukKedaluwarsa(Produk):
    """Turunan Produk untuk barang yang memiliki tanggal kedaluwarsa."""

    def __init__(
        self,
        kode: str,
        nama: str,
        tanggal_kedaluwarsa: str,
        kategori: str = "Umum",
        satuan: str = "pcs",
        harga_beli: int = 0,
        harga_jual: int = 0,
        stok: int = 0,
        stok_minimum: int = 5,
    ):
        super().__init__(
            kode=kode,
            nama=nama,
            kategori=kategori,
            satuan=satuan,
            harga_beli=harga_beli,
            harga_jual=harga_jual,
            stok=stok,
            stok_minimum=stok_minimum,
        )
        self.tanggal_kedaluwarsa = (tanggal_kedaluwarsa or "-").strip()

    def to_dict(self) -> dict:
        data = super().to_dict()
        data["tanggal_kedaluwarsa"] = self.tanggal_kedaluwarsa
        return data


def tambah_produk(
    daftar_produk: list,
    riwayat_transaksi: list,
    kode: str,
    nama: str,
    kategori: str,
    satuan: str,
    harga_beli: int,
    harga_jual: int,
    stok_awal: int,
    stok_minimum: int,
    tanggal_kedaluwarsa: str = "",
) -> tuple[bool, str]:
    """Validasi lalu tambahkan objek Produk / ProdukKedaluwarsa ke daftar."""
    valid, pesan = validasi_input_stok(
        kode=kode,
        nama=nama,
        harga_beli=harga_beli,
        harga_jual=harga_jual,
        jumlah=stok_awal,
        stok_minimum=stok_minimum,
        cek_kode_unik=True,
        daftar_produk=daftar_produk,
    )
    if not valid:
        return False, pesan

    exp_str = (tanggal_kedaluwarsa or "").strip()

    if exp_str:
        produk = ProdukKedaluwarsa(
            kode=kode,
            nama=nama,
            tanggal_kedaluwarsa=exp_str,
            kategori=kategori,
            satuan=satuan,
            harga_beli=harga_beli,
            harga_jual=harga_jual,
            stok=stok_awal,
            stok_minimum=stok_minimum,
        )
    else:
        produk = Produk(
            kode=kode,
            nama=nama,
            kategori=kategori,
            satuan=satuan,
            harga_beli=harga_beli,
            harga_jual=harga_jual,
            stok=stok_awal,
            stok_minimum=stok_minimum,
        )

    daftar_produk.append(produk)

    if stok_awal > 0:
        riwayat_transaksi.append(
            {
                "waktu": waktu_sekarang(),
                "kode": produk.kode,
                "nama": produk.nama,
                "jenis": "MASUK",
                "jumlah": int(stok_awal),
                "catatan": "Stok awal",
            }
        )

    return True, f"Produk '{produk.nama}' berhasil ditambahkan."


def proses_transaksi_stok(
    daftar_produk: list,
    riwayat_transaksi: list,
    kode_produk: str,
    jenis: str,
    jumlah: int,
    catatan: str = "",
) -> tuple[bool, str]:
    """Catat transaksi MASUK atau KELUAR dan perbarui stok objek Produk."""
    jenis_bersih = jenis.upper().strip()
    if jenis_bersih not in ("MASUK", "KELUAR"):
        return False, "Jenis transaksi harus MASUK atau KELUAR."
    if int(jumlah) <= 0:
        return False, "Jumlah transaksi harus lebih dari 0."

    target = None
    for produk in daftar_produk:
        if produk.kode == kode_produk:
            target = produk
            break

    if target is None:
        return False, "Produk tidak ditemukan."

    jumlah = int(jumlah)
    if jenis_bersih == "KELUAR" and jumlah > target.stok:
        return False, f"Stok {target.nama} tidak cukup (tersisa {target.stok} {target.satuan})."

    if jenis_bersih == "MASUK":
        target.stok += jumlah
    else:
        target.stok -= jumlah

    riwayat_transaksi.append(
        {
            "waktu": waktu_sekarang(),
            "kode": target.kode,
            "nama": target.nama,
            "jenis": jenis_bersih,
            "jumlah": jumlah,
            "catatan": catatan.strip(),
        }
    )
    return True, f"Transaksi {jenis_bersih} untuk {target.nama} berhasil dicatat."

# =====================================================================
# MILIK AULIA (0110226111) - Cek Stok Menipis & Valuasi Inventaris
# =====================================================================
def cek_stok_menipis(daftar_produk: list) -> list:
    """Kembalikan daftar produk yang stoknya menipis atau habis."""
    menipis = []
    for produk in daftar_produk:
        if produk.stok <= produk.stok_minimum:
            menipis.append(produk)
    return menipis


def hitung_valuasi_inventaris(daftar_produk: list) -> dict:
    """Hitung ringkasan unit, nilai modal, dan potensi nilai jual."""
    total_jenis = len(daftar_produk)
    total_unit = 0
    total_modal = 0
    total_potensi_jual = 0

    for produk in daftar_produk:
        total_unit += produk.stok
        total_modal += produk.nilai_modal()
        total_potensi_jual += produk.nilai_jual()

    return {
        "total_jenis": total_jenis,
        "total_unit": total_unit,
        "total_modal": total_modal,
        "total_potensi_jual": total_potensi_jual,
    }