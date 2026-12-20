# =====================================================================
# MILIK ARIF (0110226067) - Class OOP, Tambah Produk & Transaksi Stok
# =====================================================================
class Produk:
    """Representasi barang di inventaris toko."""

    def _init_(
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

    def _init_(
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
        super()._init_(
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

    if tanggal_kedaluwarsa.strip():
        produk = ProdukKedaluwarsa(
            kode=kode,
            nama=nama,
            tanggal_kedaluwarsa=tanggal_kedaluwarsa,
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

