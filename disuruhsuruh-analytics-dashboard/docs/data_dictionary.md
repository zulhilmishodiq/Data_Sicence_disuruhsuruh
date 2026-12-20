# Data Dictionary & Aturan Data — DisuruhSuruh

## 1. Struktur & Grain Dataset

- **Grain Data:** **1 baris = 1 catatan penugasan petugas** pada sebuah order. Satu `ID Order` dapat muncul lebih dari 1 baris apabila dikerjakan oleh beberapa petugas secara bersamaan.
- **Periode Cakupan Awal:** Oktober 2026 (`516` baris bersih) dan November 2026 (`557` baris bersih) dengan total `1.073` baris transaksi valid.
- **Skalabilitas Multi-Bulan:** Sistem mendukung penambahan file bulan berikutnya secara dinamis menggunakan kombinasi `period_key` + `order_id`.

---

## 2. Tabel Definisi Kolom Standar (`df_final`)

| Nama Kolom           | Kolom Sumber (Okt / Nov)    | Tipe Data        | Nullable | Definisi & Aturan Pengolahan                                                                                  |
| :------------------- | :-------------------------- | :--------------- | :------- | :------------------------------------------------------------------------------------------------------------ |
| `order_date`         | `Tanggal`                   | `datetime64[ns]` | Ya       | Tanggal transaksi (`YYYY-MM-DD`). Anomali tahun `2025` pada Oktober dikoreksi menjadi `2026`.                 |
| `customer_id`        | `Cust` / `ID Cust`          | `string`         | Ya       | Kode unik pelanggan (dinormalisasi huruf kapital, misal `DSS076`). Nilai kosong dibiarkan `NaN`.              |
| `order_id`           | `ID Order`                  | `string`         | Ya       | Kode identifikasi order per bulan (misal `dss001`). Di-reset setiap awal bulan.                               |
| `staff_name`         | `Petugas`                   | `string`         | Ya       | Nama petugas pelaksana yang telah dibersihkan spasi dan distandardisasi penulisannya.                         |
| `cash`               | `Cash`                      | `float64`        | Ya       | Nominal uang tunai/pembayaran transaksi per baris penugasan petugas (dalam Rupiah).                           |
| `admin_fee`          | `Potongan Admin`            | `float64`        | Ya       | Nominal potongan komisi untuk admin per baris penugasan. Nilai `0` adalah valid (admin internal).             |
| `freelancer_payment` | `Uang Freelence`            | `float64`        | Ya       | Nominal hak pembayaran untuk petugas/freelancer per baris penugasan.                                          |
| `car_cost`           | `Biaya Mobil`               | `float64`        | Ya       | Biaya/komponen operasional mobil per baris penugasan (khusus layanan angkutan).                               |
| `service_type`       | `Keterangan` / `Jenis Jasa` | `string`         | Tidak    | Kategori layanan standar: `Jasa Antar`, `Jasa Bersih-Bersih`, `Jasa Angkutan`, `Jasa Lainnya`, atau `Cancel`. |
| `detail`             | `Detail`                    | `string`         | Ya       | Catatan deskripsi rincian pesanan dari admin.                                                                 |
| `pickup_area`        | `Daerah Pengambilan`        | `string`         | Ya       | Nama wilayah/kelurahan titik pengambilan barang atau lokasi awal layanan.                                     |
| `stopover_area`      | `Daerah Singgahan`          | `string`         | Ya       | Nama wilayah titik singgah sebelum pengantaran akhir (jika ada).                                              |
| `delivery_area`      | `Daerah Pengantaran`        | `string`         | Ya       | Nama wilayah/kelurahan tujuan akhir pengantaran.                                                              |
| `period_key`         | _(Kolom Turunan)_           | `string`         | Tidak    | Kunci periode kronologis berformat `YYYY-MM` (contoh: `2026-10`, `2026-11`).                                  |
| `source_file`        | _(Kolom Turunan)_           | `string`         | Tidak    | Label bulan tampilan untuk UI dan filter (contoh: `Oktober 2026`, `November 2026`).                           |
| `is_cancel`          | _(Kolom Turunan)_           | `bool`           | Tidak    | `True` jika `service_type == "Cancel"`, selain itu `False`.                                                   |
| `is_missing_date`    | _(Kolom Turunan)_           | `bool`           | Tidak    | `True` jika `order_date` kosong (`NaT`), transaksi tetap dipertahankan dalam perhitungan.                     |
| `unique_order_key`   | _(Kolom Turunan)_           | `string`         | Ya       | Kunci unik order lintas bulan dengan format `{period_key}_{order_id}` untuk mencegah bentrok ID antarbulan.   |

---

## 3. Aturan Standardisasi & Pembersihan Data

1. **Mapping Nama Petugas (`staff_name`):**
   - `-Nicky` → `Nicky`
   - `Nabill` → `Nabil` _(dipisahkan dari `Nabil Makarim`)_
   - `Ridho A` → `Ridho Aditia`
   - `samrida` → `Samrida`
   - `yusril` → `Yusril`
   - `Trtiono` → `Triono`
2. **Mapping Kategori Layanan (`service_type`):**
   - `Jasa Perbaikan` → `Jasa Lainnya`
   - Seluruh kategori dinormalisasi ke format _Title Case_ (`Jasa Bersih-Bersih` tetap dipertahankan).
3. **Pembersihan Artefak & Nilai Kosong:**
   - Kolom kosong bawaan spreadsheet (`Unnamed: 13`–`Unnamed: 25` pada Oktober) dan kolom bantu manual (`Hitung Order`, `Hitung Cust` pada November) dibuang.
   - 5 baris kosong non-transaksi di bagian akhir file November dihapus.
   - Tanda `-` dan string kosong diubah menjadi `NaN`, sedangkan angka `0` dipertahankan sebagai nilai numerik `0.0`.
