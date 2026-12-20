# Panduan Penggunaan — DisuruhSuruh Analytics Dashboard

Dokumen ini menjelaskan cara menggunakan aplikasi dasbor analitik **DisuruhSuruh** yang sudah di-*deploy* (untuk pemilik usaha, tim operasional, maupun penilai), termasuk cara memperbarui data, membaca ringkasan KPI, memakai filter interaktif, dan mencocokkan angka dengan catatan verifikasi.

## 1. Mengakses Aplikasi yang Sudah Di-*Deploy*

1. Buka tautan aplikasi web/dasbor yang sudah dibagikan: https://disuruhsuruh-analytics-dashboard-nszaksqh8d238hpve2wfjg.streamlit.app/interactive_analisis 
2. Tunggu hingga halaman awal selesai memuat dataset aktif (secara bawaan menggunakan pencatatan orderan manual Excel Oktober dan November 2026).
3. Jika aplikasi berjalan di balik portal/autentikasi, masuk menggunakan akun yang disediakan lalu buka menu analitik/dasbor.

## 2. Memperbarui Data Bulanan di Aplikasi

1. Buka halaman utama / menu manajemen data pada dasbor.
2. Pilih berkas pencatatan orderan Excel/CSV bulanan yang berada di lokasi: data/active/Pencatatan_Orederan_disuruhsuruh...
3. Unggah berkas dan periksa pesan status:
   * **Berhasil:** Dataset aktif diperbarui dan berkas sebelumnya diarsipkan agar tidak tertimpa.
   * **Gagal / Peringatan:** Periksa kembali nama kolom atau format berkas; dataset aktif tetap dipertahankan tanpa terhapus.

## 3. Membaca Ringkasan di Halaman Dashboard Analisis

Buka menu **Dashboard Analisis** untuk memantau kondisi usaha secara cepat:

* **Operasional:** Pesanan selesai (`979`), pesanan batal (`41` / `4,02%`), petugas aktif (`61`), total tugas (`1.022`, rata-rata `1,04` tugas per pesanan), serta jumlah pelanggan berbeda (`343` pada pesanan selesai; `350` keseluruhan).
* **Keuangan (dipisah per pos):** Total uang masuk (*cash*) `Rp 57.821.000`, potongan admin `Rp 10.090.700`, uang freelance/petugas `Rp 45.009.300`, dan biaya operasional mobil `Rp 6.505.000`.
* **Layanan & *Insight*:** Bandingkan jumlah pesanan per jenis layanan (misalnya dominasi **Jasa Antar**) dan nilai tunai tertinggi (misalnya **Jasa Bersih-Bersih**) beserta rekomendasi singkat yang muncul.

## 4. Memakai Filter di Halaman Interactive Analisis

1. Buka menu **Interactive Analisis**.
2. Pilih filter sesuai kebutuhan: **Bulan**, **Rentang Tanggal**, **Jenis Layanan**, **Petugas**, atau ketik **Wilayah**.
3. Periksa bahwa kartu ringkasan, grafik, dan tabel rincian ikut berubah sesuai pilihan.
4. Jika kombinasi filter tidak menemukan data, pastikan halaman menampilkan pesan kosong yang jelas tanpa *error* aplikasi, lalu klik reset/bersihkan filter untuk kembali ke data penuh.

## 5. Mencocokkan Hasil dengan Bukti Verifikasi (Untuk Project Brief)

* Bandingkan angka pada dasbor *deploy* dengan hasil pada notebook verifikasi (`[link tests/test_kpi_gabungan.ipynb]`, acuan `1.073` baris gabungan bersih) dan catatan analisis (`[link notebooks/disuruhsuruh_analytics_pipeline.ipynb]`).
* Cantumkan tautan aplikasi yang sudah di-*deploy* beserta dokumen ini pada bagian **Hasil Data Science**, **Checklist Teknis dan Bukti**, dan **Ringkasan Pengujian dan Evaluasi**.

## 6. Catatan Menjalankan Lokal (Opsional / Cadangan)

Jika tautan *deploy* sedang pemeliharaan atau perlu pengecekan offline, jalankan dari root proyek di `venv`:

```text
pip install -r requirements.txt
streamlit run app.py
```
