# Data Science DisuruhSuruh (`Data_Science_Disuruhsuruh`)

Dokumentasi awal untuk pekerjaan tim Data Science pada layanan operasional lokal DisuruhSuruh (Kota Samarinda). Repositori ini berfokus pada penyediaan dataset terkalibrasi, analisis data, serta komponen analitik pendukung dashboard (bukan penggabungan lintas divisi di luar cakupan Data Science).

## Cakupan Kerja Tim Data Science

- **Pembuatan & Kurasi Dataset**: Menyusun dataset terkalibrasi untuk mendukung pemodelan *machine learning* (prediksi harga berbasis regresi serta analisis sentimen dan pemantauan aspek ulasan pelanggan).
- **Analitik & Pipeline Data**: Mengolah pencatatan transaksi harian/bulanan (`.xlsx`, `.xls`, atau `.csv`), menstandardisasi skema, menghitung KPI operasional dan keuangan, serta menyediakan logika filter dan *business insights* yang dikonsumsi oleh antarmuka dashboard.

## 1. Pembuatan & Kurasi Dataset

Kumpulan dataset terkalibrasi untuk mendukung dua modul utama pada sistem dan dashboard analitik:

- **Prediksi Harga — Regresi**
  - Memberikan estimasi harga pengiriman dan jasa kebersihan yang transparan dan konsisten secara *real-time* pada layanan Antar Barang (Motor & Mobil) serta Titip Beli.
  - Membantu simulasi tarif (*what-if analysis*) dan proyeksi pendapatan operasional berdasarkan jarak tempuh jalan raya serta parameter tambahan.
- **Sentiment Analysis & Aspect Monitoring (Analisis Sentimen Ulasan — Klasifikasi Teks)**
  - Mengklasifikasikan ulasan pelanggan berbahasa Indonesia ke dalam sentimen Positif (1) dan Negatif (0).
  - Memantau kualitas layanan lapangan (kecepatan kurir, sikap petugas, kondisi barang, hingga kebersihan ruangan & tandon air) pada analitik ulasan.

### Metode Pembuatan Dataset

Karena keterbatasan catatan transaksi historis UMKM lokal, dataset dibangun dengan pendekatan *Hybrid Data Generation & Curation*:

- **Dataset Prediksi Harga**
  - **Pemodelan Spasial & Jarak Rute Aktual (`geopy` + OSRM)**: Mengonversi koordinat 10 kecamatan di Kota Samarinda dan 9 titik pusat perbelanjaan lokal menggunakan Nominatim, lalu menghitung jarak tempuh berkendara aktual di jalan raya melalui OSRM dengan bobot peluruhan jarak (*distance decay*).
  - **Ekstraksi Parameter Empiris Dataset Publik & Kalibrasi Lokal**
    - **Antar Barang Motor & Mobil (Pickup)** (masing-masing 2.000 baris): Mengintegrasikan distribusi jarak mikro perkotaan dari Olist Brazilian E-Commerce serta rasio berat paket dan layanan prioritas dari Logistics Delivery Cost (`raw_delivery_data`) dan Indonesia E-Commerce Logistics yang dikalibrasi dengan pola transaksi UMKM.
    - **Titip Beli** (2.000 baris): Mengekstrak distribusi jumlah item per keranjang dari Dunnhumby Complete Journey (dibatasi 1–15 item) serta mengklasifikasikan tingkat kesulitan fisik produk berdasarkan atribut dimensi dan berat dari Omnichannel Retail Dataset.
  - **Kalkulasi Tarif Deterministik & Stratified Split**: Menghitung target `total_price` sesuai rumus tarif proyek tiap layanan, lalu membagi proporsional menjadi 80% data latih (*train*) dan 20% data uji (*test*) menggunakan *stratified sampling* berbasis kuantil harga tanpa *resampling*.
- **Dataset Analisis Sentimen Review**
  - **Kurasi & Penyaringan Data Publik Indonesia**: Menggabungkan ~80% ulasan manusia asli berbahasa Indonesia (review pengiriman/kurir siRendy dan review kebersihan layanan rakkaalhazimi), menyaring *noise* teknis aplikasi/produk *e-commerce* yang tidak relevan, membersihkan *label noise*, menghilangkan kelas netral/ambigu, serta mempertahankan kata negasi (`tidak`, `gak`, `belum`, `kurang`).
  - **Pengayaan Domain Lokal & Gold Test Set**: Menambahkan ~20% korpus pengaya istilah lokal (seperti kuras tandon/toren air, *helper pickup*, dan titip beli pasar) serta menyusun 200 baris Gold Test Set (`sentiment_test_disuruhsuruh.csv`) yang seimbang di seluruh kategori layanan.

## 2. Modul Analitik & Dashboard Data Science

Komponen yang disiapkan tim Data Science untuk mengolah data transaksi (`.xlsx`, `.xls`, `.csv`) dan menyuplai metrik ke dashboard:

- **Manajemen & Validasi Dataset (`app.py`)**
  - Unggah dataset transaksi bulan baru dengan deteksi periode bulan/tahun otomatis.
  - Validasi skema kolom wajib, koreksi anomali tanggal, dan pembersihan artefak *spreadsheet* sebelum penyimpanan.
  - Pengelolaan dataset lintas bulan (penambahan bulan baru maupun penggantian dataset aktif dengan arsip ke `data/archive/`).
- **Ringkasan KPI & Analitik (`pages/Dashboard_Analisis.py` & `services/dashboard_analytics.py`)**
  - Indikator operasional: *Completed Orders*, *Cancel Orders & Cancel Rate*, *Active Staff & Total Penugasan*, dan *Unique Customers*.
  - Indikator keuangan terpisah: *Total Cash*, *Potongan Admin*, *Uang Freelance*, dan *Biaya Mobil*.
  - Agregasi tren harian, perbandingan antarbulan (*Month-over-Month*), distribusi jenis layanan, peringkat petugas dan wilayah, serta *Business Insights*.
- **Analisis Interaktif (`pages/Interactive_Analisis.py` & `services/interactive_analytics.py`)**
  - Penyaringan berdasarkan Bulan, Rentang Tanggal, Jenis Layanan, Petugas, dan Kata Kunci Wilayah.
  - Pembaruan metrik, grafik, *insight*, dan tabel rincian secara reaktif, termasuk penanganan *empty state*.

## 3. Referensi Dokumentasi & Pengujian

- Panduan penggunaan dashboard: `docs/cara_penggunaan.md`
- Kamus kolom & aturan pembersihan: `docs/data_dictionary.md`
- Pemetaan pertanyaan bisnis & metrik: `docs/pertanyaan_bisnis.md`
- Pipeline & verifikasi KPI: `notebooks/disuruhsuruh_analytics_pipeline.ipynb` dan `tests/test_kpi_gabungan.ipynb`
