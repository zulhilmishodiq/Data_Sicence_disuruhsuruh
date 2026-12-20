# DisuruhSuruh Business Analytics Dashboard

Dashboard analitik operasional dan keuangan untuk UMKM **DisuruhSuruh**. Aplikasi ini dirancang untuk mengolah pencatatan transaksi harian/bulanan (format `.xlsx`, `.xls`, atau `.csv`), menstandardisasi data secara otomatis, serta menyajikan ringkasan kinerja menyeluruh maupun analisis interaktif berbasis filter.

---

## Fitur Utama

1. **Manajemen & Validasi Dataset Dinamis (`app.py`)**
   - Mendukung unggah dataset transaksi bulan baru secara dinamis (otomatis mendeteksi periode bulan/tahun tanpa mengubah kode).
   - Validasi skema kolom wajib, koreksi anomali tanggal, serta pembersihan artefak spreadsheet sebelum data disimpan.
   - Menyediakan mode **Tambah Bulan Baru** (menggabungkan lintas bulan secara otomatis) maupun **Ganti Dataset Aktif** (mengarsipkan file lama ke `data/archive/`).
2. **Dashboard Analisis (`pages/Dashboard_Analisis.py`)**
   - Menampilkan 4 kartu KPI Operasional (_Completed Orders_, _Cancel Orders & Cancel Rate_, _Active Staff & Total Penugasan_, _Unique Customers_).
   - Menampilkan 4 kartu KPI Keuangan secara terpisah (_Total Cash_, _Potongan Admin_, _Uang Freelance_, _Biaya Mobil_).
   - Visualisasi tren order harian, perbandingan performa antarbulan (_Month-over-Month_), distribusi jenis layanan, Top 10 petugas teraktif, Top 10 wilayah pengambilan/pengantaran, serta ringkasan _Business Insights_ otomatis.
3. **Interactive Analisis (`pages/Interactive_Analisis.py`)**
   - Penyaringan data dinamis berdasarkan **Bulan**, **Rentang Tanggal**, **Jenis Layanan**, **Petugas**, dan **Kata Kunci Wilayah**.
   - Seluruh metrik KPI, grafik, _insight_, dan tabel rincian transaksi diperbarui secara reaktif sesuai filter yang dipilih, lengkap dengan penanganan _empty state_.

---

## Struktur Direktori Proyek

```text
disuruhsuruh-analytics-dashboard/
├── README.md
├── requirements.txt
├── app.py
├── docs/
│   ├── data_dictionary.md
│   └── pertanyaan_bisnis.md
├── pages/
│   ├── Dashboard_Analisis.py
│   └── Interactive_Analisis.py
├── notebooks/
│   └── disuruhsuruh_analytics_pipeline.ipynb
├── data/
│   ├── active/
│   │   ├── Pencatatan_Orderan_disuruhsuruh_oktober.xlsx
│   │   └── Pencatatan_Orderan_disuruhsuruh_november(1).xlsx
│   └── archive/
└── services/
    ├── __init__.py
    ├── preprocessing.py
    ├── dashboard_analytics.py
    ├── interactive_analytics.py
    └── business_insights.py
```
