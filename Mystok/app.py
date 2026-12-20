"""
Antarmuka Streamlit - Mystok (Aplikasi Manajemen Inventaris Stok Toko)
Memanggil modul logika.py tanpa SQLite agar aman di Streamlit Community Cloud.
"""

import pandas as pd
import streamlit as st

from logika import (
    ProdukKedaluwarsa,
    cari_produk_rekursif,
    cek_stok_menipis,
    hitung_valuasi_inventaris,
    proses_transaksi_stok,
    rupiah,
    tambah_produk,
)


def init_state():
    """Inisialisasi data awal di session_state agar tidak hilang saat rerun."""
    if "daftar_produk" not in st.session_state:
        st.session_state.daftar_produk = []
    if "riwayat_transaksi" not in st.session_state:
        st.session_state.riwayat_transaksi = []


def tampilkan_tabel_inventaris(daftar_produk: list):
    """Tampilkan tabel inventaris dalam bentuk DataFrame."""
    if not daftar_produk:
        st.info("Belum ada data barang. Tambahkan dulu di menu **Data Barang**.")
        return

    rows = [p.to_dict() for p in daftar_produk]
    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, hide_index=True)

    csv_bytes = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Unduh CSV Inventaris",
        data=csv_bytes,
        file_name="mystok_inventaris.csv",
        mime="text/csv",
    )


def form_transaksi(jenis: str):
    """Form pencatatan transaksi barang MASUK atau KELUAR."""
    judul = "Barang Masuk" if jenis == "MASUK" else "Barang Keluar"
    st.header(judul)

    daftar_produk = st.session_state.daftar_produk
    if not daftar_produk:
        st.info("Belum ada data barang. Tambahkan dulu di menu **Data Barang**.")
        return

    opsi = {
        f"{p.kode} - {p.nama} (stok: {p.stok} {p.satuan})": p.kode
        for p in daftar_produk
    }

    with st.form(f"form_{jenis}", clear_on_submit=True):
        label_terpilih = st.selectbox("Pilih barang", list(opsi.keys()))
        jumlah = st.number_input("Jumlah", min_value=1, step=1)
        catatan = st.text_input("Catatan (opsional)", placeholder="Mis. pemasok / pembeli")
        kirim = st.form_submit_button("Catat Transaksi")

    if kirim:
        kode_produk = opsi[label_terpilih]
        ok, pesan = proses_transaksi_stok(
            daftar_produk=st.session_state.daftar_produk,
            riwayat_transaksi=st.session_state.riwayat_transaksi,
            kode_produk=kode_produk,
            jenis=jenis,
            jumlah=int(jumlah),
            catatan=catatan,
        )
        if ok:
            st.success(pesan)
            st.rerun()
        else:
            st.error(pesan)


def halaman_dashboard():
    st.header("Dashboard")
    daftar_produk = st.session_state.daftar_produk
    if not daftar_produk:
        st.info("Belum ada data. Mulai dengan menambah barang di menu **Data Barang**.")
        return

    rekap = hitung_valuasi_inventaris(daftar_produk)
    menipis = cek_stok_menipis(daftar_produk)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Jenis Barang", rekap["total_jenis"])
    c2.metric("Total Unit", rekap["total_unit"])
    c3.metric("Nilai Stok (Modal)", rupiah(rekap["total_modal"]))
    c4.metric("Stok Menipis", len(menipis))
    st.caption(f"Potensi nilai jual seluruh stok: {rupiah(rekap['total_potensi_jual'])}")

    st.subheader("Stok Menipis / Habis")
    if not menipis:
        st.success("Semua stok aman.")
    else:
        df_menipis = pd.DataFrame([p.to_dict() for p in menipis])
        st.dataframe(
            df_menipis[["kode", "nama", "kategori", "stok", "stok_minimum", "satuan", "status"]],
            use_container_width=True,
            hide_index=True,
        )

    st.subheader("Stok per Barang")
    df_chart = pd.DataFrame([{"nama": p.nama, "stok": p.stok} for p in daftar_produk])
    st.bar_chart(df_chart.set_index("nama")["stok"])


def halaman_data_barang():
    st.header("Data Barang")
    tab_daftar, tab_tambah, tab_kelola = st.tabs(["Daftar & Cari", "Tambah", "Ubah / Hapus"])

    with tab_daftar:
        kata_kunci = st.text_input("Cari kode / nama / kategori (rekursif)")
        hasil = cari_produk_rekursif(st.session_state.daftar_produk, kata_kunci)
        tampilkan_tabel_inventaris(hasil)

        kedaluwarsa = [p for p in hasil if isinstance(p, ProdukKedaluwarsa)]
        if kedaluwarsa:
            st.caption(f"Termasuk {len(kedaluwarsa)} produk berkategori tanggal kedaluwarsa.")

    with tab_tambah:
        with st.form("form_tambah", clear_on_submit=True):
            a, b = st.columns(2)
            kode = a.text_input("Kode barang *")
            nama = b.text_input("Nama barang *")
            kategori = a.text_input("Kategori", value="Umum")
            satuan = b.text_input("Satuan", value="pcs")
            harga_beli = a.number_input("Harga beli (Rp)", min_value=0, step=500)
            harga_jual = b.number_input("Harga jual (Rp)", min_value=0, step=500)
            stok_awal = a.number_input("Stok awal", min_value=0, step=1)
            stok_min = b.number_input("Stok minimum", min_value=0, value=5, step=1)
            tgl_exp = st.text_input(
                "Tanggal kedaluwarsa (opsional, mis. 2027-06-30)",
                placeholder="Kosongkan jika barang non-kedaluwarsa",
            )
            simpan = st.form_submit_button("Simpan Produk")

        if simpan:
            ok, pesan = tambah_produk(
                daftar_produk=st.session_state.daftar_produk,
                riwayat_transaksi=st.session_state.riwayat_transaksi,
                kode=kode,
                nama=nama,
                kategori=kategori,
                satuan=satuan,
                harga_beli=int(harga_beli),
                harga_jual=int(harga_jual),
                stok_awal=int(stok_awal),
                stok_minimum=int(stok_min),
                tanggal_kedaluwarsa=tgl_exp,
            )
            if ok:
                st.success(pesan)
                st.rerun()
            else:
                st.error(pesan)

    with tab_kelola:
        daftar_produk = st.session_state.daftar_produk
        if not daftar_produk:
            st.info("Belum ada data barang.")
            return

        opsi = {f"{p.kode} - {p.nama}": p for p in daftar_produk}
        pilihan = st.selectbox("Pilih barang", list(opsi.keys()), key="pilih_kelola")
        produk = opsi[pilihan]

        with st.form("form_ubah"):
            a, b = st.columns(2)
            nama_baru = a.text_input("Nama barang", value=produk.nama)
            kategori_baru = b.text_input("Kategori", value=produk.kategori)
            satuan_baru = a.text_input("Satuan", value=produk.satuan)
            stok_min_baru = b.number_input(
                "Stok minimum", min_value=0, value=int(produk.stok_minimum), step=1
            )
            harga_beli_baru = a.number_input(
                "Harga beli (Rp)", min_value=0, value=int(produk.harga_beli), step=500
            )
            harga_jual_baru = b.number_input(
                "Harga jual (Rp)", min_value=0, value=int(produk.harga_jual), step=500
            )
            simpan_ubah = st.form_submit_button("Simpan Perubahan")

        if simpan_ubah:
            if not nama_baru.strip():
                st.error("Nama barang tidak boleh kosong.")
            else:
                produk.nama = nama_baru.strip()
                produk.kategori = (kategori_baru or "Umum").strip()
                produk.satuan = (satuan_baru or "pcs").strip()
                produk.stok_minimum = int(stok_min_baru)
                produk.harga_beli = int(harga_beli_baru)
                produk.harga_jual = int(harga_jual_baru)
                st.success("Perubahan disimpan.")
                st.rerun()

        st.divider()
        yakin = st.checkbox("Saya yakin ingin menghapus barang ini dari daftar")
        if st.button("Hapus Barang", disabled=not yakin):
            st.session_state.daftar_produk = [
                p for p in st.session_state.daftar_produk if p.kode != produk.kode
            ]
            st.success("Barang dihapus.")
            st.rerun()


def halaman_riwayat():
    st.header("Riwayat Transaksi")
    riwayat = st.session_state.riwayat_transaksi
    if not riwayat:
        st.info("Belum ada transaksi.")
        return

    jenis = st.radio("Filter", ["Semua", "MASUK", "KELUAR"], horizontal=True)
    data = riwayat if jenis == "Semua" else [r for r in riwayat if r["jenis"] == jenis]
    df = pd.DataFrame(list(reversed(data)))
    st.dataframe(df, use_container_width=True, hide_index=True)

    st.download_button(
        "Unduh CSV Riwayat",
        df.to_csv(index=False).encode("utf-8"),
        "mystok_riwayat.csv",
        "text/csv",
    )


def main():
    st.set_page_config(page_title="Mystok - Inventaris Toko", page_icon="📦", layout="wide")
    init_state()

    st.sidebar.title("Mystok")
    st.sidebar.caption("Manajemen Inventaris Stok Toko")
    menu = st.sidebar.radio(
        "Menu",
        ["Dashboard", "Data Barang", "Barang Masuk", "Barang Keluar", "Riwayat Transaksi"],
    )

    if menu == "Dashboard":
        halaman_dashboard()
    elif menu == "Data Barang":
        halaman_data_barang()
    elif menu == "Barang Masuk":
        form_transaksi("MASUK")
    elif menu == "Barang Keluar":
        form_transaksi("KELUAR")
    else:
        halaman_riwayat()


if __name__ == "__main__":
    main()