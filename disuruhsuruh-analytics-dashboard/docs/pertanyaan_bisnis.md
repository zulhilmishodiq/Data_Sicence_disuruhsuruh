# Pertanyaan Bisnis, Definisi KPI, & Pemetaan Analitik — DisuruhSuruh

Dokumen ini menjadi acuan pemetaan antara kebutuhan pemilik UMKM (**DisuruhSuruh**), metrik KPI yang dihitung oleh modul Data Science, dan visualisasi yang ditampilkan pada halaman **Dashboard Analisis** maupun **Interactive Analisis**.

---

## 1. Daftar Pertanyaan Bisnis Utama

| Kode      | Pertanyaan Bisnis                                                                                        | Metode Analisis / Metrik Terkait                                                                                                                           | Komponen Visualisasi / Output                                                    |
| :-------- | :------------------------------------------------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------- |
| **PB-01** | Berapa total pesanan yang berhasil diselesaikan dan berapa tingkat pembatalan order?                     | Menghitung `unique_order_key` pada baris non-cancel (`Completed Orders`) serta rasio pembatalan (`Cancel Rate %`).                                         | Kartu KPI `Completed Orders` dan `Cancel Orders (Cancel Rate)`                   |
| **PB-02** | Berapa banyak petugas aktif yang terlibat dan bagaimana rata-rata beban penugasan per order?             | Menghitung jumlah `staff_name` unik pada order selesai, total baris penugasan, dan rasio penugasan per order.                                              | Kartu KPI `Active Staff / Penugasan`                                             |
| **PB-03** | Berapa jumlah pelanggan unik yang menggunakan layanan DisuruhSuruh?                                      | Menghitung `customer_id` unik yang valid pada transaksi selesai (`Unique Customers`).                                                                      | Kartu KPI `Unique Customers`                                                     |
| **PB-04** | Bagaimana rincian arus nominal keuangan operasional (Cash, Potongan Admin, Uang Freelance, Biaya Mobil)? | Menjumlahkan masing-masing kolom keuangan secara terpisah pada transaksi selesai (non-cancel).                                                             | 4 Kartu KPI Keuangan terpisah (tanpa penggabungan laba bersih)                   |
| **PB-05** | Bagaimana tren volume order harian dan perbandingan performa antarbulan (Oktober vs November)?           | Agregasi jumlah order selesai dan nominal `cash` per tanggal (`daily_trend`) dan per bulan (`monthly_comparison`).                                         | Grafik Garis Tren Harian, Grafik Batang Perbandingan Bulanan, & Insight MoM      |
| **PB-06** | Jenis layanan apa yang paling diminati dan paling besar kontribusi nilainya?                             | Distribusi jumlah order, penugasan, dan nominal keuangan berdasarkan `service_type` (`Jasa Antar`, `Jasa Bersih-Bersih`, `Jasa Angkutan`, `Jasa Lainnya`). | Grafik Batang Distribusi Jenis Layanan                                           |
| **PB-07** | Siapa petugas dengan volume penugasan dan penyelesaian order tertinggi?                                  | Pemeringkatan 10 petugas teratas berdasarkan total penugasan dan order selesai (`top_staff`).                                                              | Grafik Batang Top 10 Petugas Teraktif                                            |
| **PB-08** | Wilayah/kelurahan mana saja yang paling sering menjadi titik pengambilan dan pengantaran?                | Agregasi frekuensi kemunculan wilayah pada kolom `pickup_area` dan `delivery_area` (`top_areas`).                                                          | Tabel Top 10 Daerah Pengambilan & Top 10 Daerah Pengantaran                      |
| **PB-09** | Bagaimana performa bisnis jika dilihat pada periode, layanan, petugas, atau wilayah tertentu saja?       | Penyaringan multi-parameter secara dinamis yang menghitung ulang seluruh KPI, grafik, dan insight pada subset data.                                        | Halaman **Interactive Analisis** (Filter Panel + Grafik Reaktif + Tabel Rincian) |

---

## 2. Rumus & Definisi Baku KPI

### A. KPI Operasional

1. **Completed Orders:** Jumlah nilai unik `unique_order_key` dengan kondisi `is_cancel == False` dan `order_id` tidak kosong.
2. **Cancel Orders:** Jumlah nilai unik `unique_order_key` dengan kondisi `is_cancel == True` dan `order_id` tidak kosong.
3. **Cancel Rate (%):**
   $$\text{Cancel Rate} = \left( \frac{\text{Cancel Orders}}{\text{Completed Orders} + \text{Cancel Orders}} \right) \times 100$$
4. **Total Staff Assignments:** Total baris transaksi selesai (`is_cancel == False`).
5. **Active Staff:** Jumlah nilai unik `staff_name` yang valid pada baris transaksi selesai (`is_cancel == False`).
6. **Unique Customers:** Jumlah nilai unik `customer_id` yang valid pada baris transaksi selesai (`is_cancel == False`).

### B. KPI Keuangan (Hanya Transaksi Selesai / `is_cancel == False`)

1. **Total Cash:** $\sum \text{cash}$
2. **Total Potongan Admin:** $\sum \text{admin\_fee}$
3. **Total Uang Freelance:** $\sum \text{freelancer\_payment}$
4. **Total Biaya Mobil:** $\sum \text{car\_cost}$

_(Catatan: Keempat komponen keuangan di atas wajib ditampilkan secara terpisah dan tidak dikurangkan menjadi asumsi laba bersih karena belum ada definisi struktur biaya operasional tetap dari pihak UMKM)._
