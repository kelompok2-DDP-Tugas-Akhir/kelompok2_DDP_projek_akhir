Mystok - Aplikasi Manajemen Inventaris Stok Toko

Aplikasi web sederhana berbasis Python dan Streamlit untuk membantu pemilik toko, UMKM, atau pengurus koperasi kampus mencatat barang masuk/keluar, memantau stok menipis, mencari produk secara rekursif, serta menghitung valuasi persediaan.

Tautan Aplikasi & Repositori
- Aplikasi Streamlit: https://kelompok2-ddp-tugas-akhir-kelompok2-ddp-projek-mystokapp-ahtvy4.streamlit.app/
- Repositori GitHub: https://github.com/orgs/kelompok2-DDP-Tugas-Akhir/repositories
Fitur Utama
- Manajemen Data Produk: Tambah, ubah, dan hapus data barang (termasuk dukungan tanggal kedaluwarsa lewat pewarisan class).
- Transaksi Barang Masuk & Keluar: Validasi ketersediaan stok sebelum pengurangan serta pencatatan riwayat transaksi.
- Peringatan Stok Menipis: Deteksi otomatis barang yang stoknya habis atau mencapai batas minimum.
- Pencarian Produk Rekursif: Pencarian berdasarkan kode, nama, atau kategori.
- Dashboard & Laporan Valuasi: Ringkasan jenis barang, total unit, nilai modal, potensi nilai jual, grafik stok, dan ekspor CSV.

Struktur Proyek
mystok-app/
├── app.py            # Antarmuka Streamlit & pengelolaan st.session_state
├── logika.py         # Modul OOP (Produk, ProdukKedaluwarsa) dan fungsi logika
├── requirements.txt  # Daftar dependensi (streamlit, pandas)
└── README.md         # Dokumentasi proyek

Cara Menjalankan di Lokal
1. Pastikan Python sudah terpasang, lalu masuk ke folder proyek.
2. Pasang dependensi:
   python -m pip install -r requirements.txt
3. Jalankan aplikasi:
   python -m streamlit run app.py

Pembagian Peran & Kontribusi (Kelompok 2 - T101)
- Aulia Nur Fatihah (0110226111) - Analis dan Perancang: cek_stok_menipis(), hitung_valuasi_inventaris(), rancangan alur
- Arif Fiqri Risqullah (0110226067) - Pengembang Logika: Produk, ProdukKedaluwarsa, tambah_produk(), proses_transaksi_stok()
- Alfarabie Samudra (0110226084) - Pengembang Antarmuka & Deploy: app.py, st.session_state, repositori & deploy Streamlit
- Riefky Gus Maula (0110226016) - Penguji dan Dokumentasi: cari_produk_rekursif(), validasi_input_stok(), kasus uji, README.md

Referensi & Catatan Penggunaan AI
- Python Software Foundation, Python Documentation ([https://www.python.org](https://www.python.org))
- Streamlit Inc., Streamlit Documentation ([https://docs.streamlit.io](https://docs.streamlit.io))
- Penggunaan AI Gemini: Asisten AI digunakan untuk membantu menyusun kerangka pemisahan modul, meninjau alur logika, serta mendraf dokumentasi; seluruh kode telah diuji dan dipahami oleh anggota kelompok.
