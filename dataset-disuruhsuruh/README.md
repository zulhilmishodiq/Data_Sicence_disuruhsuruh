# Disuruhsuruh - Datasets

Repositori ini berisi kumpulan dataset terkalibrasi untuk mendukung pengembangan model machine learning pada aplikasi layanan operasional lokal **Disuruhsuruh** (Kota Samarinda).

## Kegunaan Dataset

Dataset dalam repositori ini dirancang untuk mendukung dua modul utama pada sistem dan dashboard analitik:

1. **Prediksi Harga - Regresi:**
   * Memberikan estimasi harga pengiriman dan jasa kebersihan yang transparan serta konsisten secara *real-time* di 2 layanan operasional (**Antar Barang (Motor & Mobil)**, dan **Titip Beli**).
   * Membantu pemilik usaha melakukan simulasi tarif (*what-if analysis*) dan proyeksi pendapatan operasional berdasarkan jarak tempuh jalan raya dan parameter tambahan lainnya.
2. **Sentiment Analysis & Aspect Monitoring (Analisis Sentimen Ulasan - Klasifikasi Teks):**
   * Mengklasifikasikan ulasan pelanggan berbahasa Indonesia ke dalam sentimen **Positif (`1`)** dan **Negatif (`0`)**.
   * Memantau kualitas layanan lapangan (*kecepatan kurir, sikap petugas, kondisi barang, hingga kebersihan ruangan & tandon air*) pada dashboard analitik.

## Metode Pembuatan Dataset

Karena keterbatasan catatan transaksi historis UMKM lokal, seluruh dataset dibangun menggunakan pendekatan ***Hybrid Data Generation & Curation*** yang memadukan tiga komponen utama:

### 1. Dataset Prediksi Harga
* **Pemodelan Spasial & Jarak Rute Aktual (`geopy` + OSRM):**
  * **Layanan Kurir & Titip Beli:** Mengonversi koordinat 10 kecamatan di Kota Samarinda dan 9 titik pusat perbelanjaan lokal menggunakan Nominatim, lalu menghitung jarak tempuh berkendara aktual di jalan raya melalui *Open Source Routing Machine* (OSRM) dengan bobot peluruhan jarak (*distance decay*).
* **Ekstraksi Parameter Empiris Dataset Publik & Kalibrasi Lokal:**
  * **Antar Barang Motor & Mobil (Pickup) (masing-masing 2.000 baris):** Mengintegrasikan distribusi jarak mikro perkotaan dari *Olist Brazilian E-Commerce* serta rasio berat paket dan layanan prioritas dari *Logistics Delivery Cost* (`raw_delivery_data`) dan *Indonesia E-Commerce Logistics* yang dikalibrasi agar selaras dengan pola transaksi UMKM.
  * **Titip Beli (2.000 baris):** Mengekstrak distribusi jumlah item per keranjang dari *Dunnhumby Complete Journey* (dibatasi 1–15 item) serta mengklasifikasikan tingkat kesulitan fisik produk berdasarkan atribut dimensi dan berat dari *Omnichannel Retail Dataset*.
* **Kalkulasi Tarif Deterministik & Stratified Split:** Menghitung target `total_price` mengikuti rumus tarif proyek pada masing-masing layanan, kemudian membaginya secara proporsional menjadi **80% data latih (`train`)** dan **20% data uji (`test`)** menggunakan *stratified sampling* berbasis kuantil harga tanpa *resampling*.

### 2. Dataset Analisis Sentimen Review
* **Kurasi & Penyaringan Data Publik Indonesia:** Menggabungkan ~80% ulasan manusia asli berbahasa Indonesia dari repositori publik (*review pengiriman/kurir* `siRendy` dan *review kebersihan layanan* `rakkaalhazimi`), menyaring *noise* teknis aplikasi/produk e-commerce non-relevan, membersihkan *label noise*, menghilangkan kelas netral/ambigu, serta mempertahankan kata negasi (*tidak, gak, belum, kurang*).
* **Pengayaan Domain Lokal & Gold Test Set:** Menambahkan ~20% korpus pengaya istilah lokal untuk mewakili kosakata spesifik layanan (seperti *kuras tandon/toren air*, *helper pickup*, dan *titip beli pasar*), serta menyusun **200 baris *Gold Test Set* (`sentiment_test_disuruhsuruh.csv`)** yang seimbang di seluruh kategori layanan.
