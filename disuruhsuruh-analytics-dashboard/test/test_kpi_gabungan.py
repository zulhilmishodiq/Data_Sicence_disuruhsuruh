import json
from pathlib import Path
import sys

# Pastikan root proyek terbaca oleh Python
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from services.preprocessing import load_and_merge_datasets
from services.dashboard_analytics import get_dashboard_overview
from services.interactive_analytics import run_interactive_filter

# Referensi sumber asli di Google Drive (untuk dokumentasi / verifikasi)
URL_OKTOBER = "https://docs.google.com/spreadsheets/d/1t_E1DKGrq_CdqjUPOBcaRReKSaU4bv9s/edit?usp=drive_link&ouid=112585345329619058423&rtpof=true&sd=true"
URL_NOVEMBER = "https://docs.google.com/spreadsheets/d/1ie9l0MGhIC0Ka5mcCV-BVoHdvGPOCpiU/edit?usp=drive_link&ouid=112585345329619058423&rtpof=true&sd=true"


def main():
    active_dir = ROOT_DIR / "data" / "active"
    files = sorted(
        [p for p in active_dir.glob("*") if p.suffix.lower() in {".xlsx", ".xls", ".csv"}]
    )

    print("=== 1. SUMBER DATASET ===")
    print("Link Drive Oktober  :", URL_OKTOBER)
    print("Link Drive November :", URL_NOVEMBER)
    print("File lokal aktif    :", [f.name for f in files])

    if not files:
        print("\n[GAGAL] Tidak ada file .xlsx/.xls/.csv di folder data/active/")
        return

    # Load & merge data menggunakan modul preprocessing
    df = load_and_merge_datasets(files)
    print(f"\nTotal baris bersih gabungan: {len(df)}")

    # Hitung overview dashboard (KPI, grafik, business insights)
    ov = get_dashboard_overview(df)
    op = ov["overview_kpi"]["operational"]
    fin = ov["overview_kpi"]["financial"]

    print("\n=== 2. HASIL KPI GABUNGAN (OKTOBER - NOVEMBER 2026) ===")
    print("Operasional:")
    print(json.dumps(op, indent=2))
    print("\nKeuangan:")
    print(json.dumps(fin, indent=2))

    # Cek layanan terbanyak & pemasukan tertinggi untuk Draf Project Brief
    print("\n=== 3. DISTRIBUSI JENIS LAYANAN ===")
    service_dist = ov.get("charts", {}).get("service_distribution", [])
    print(json.dumps(service_dist, indent=2, ensure_ascii=False))

    # Cek filter interaktif & empty state
    print("\n=== 4. UJI FILTER INTERAKTIF (EMPTY STATE) ===")
    empty_res = run_interactive_filter(df, staff_name="__TIDAK_ADA_TEST__")
    print("Status empty filter:", empty_res.get("status"))
    assert empty_res.get("status") == "empty", "Expected empty status saat filter tidak cocok!"

    # Verifikasi konsistensi terhadap angka target di Dashboard
    print("\n=== 5. RINGKASAN VERIFIKASI ===")
    checks = {
        "Completed Orders == 979": op.get("total_completed_orders") == 979,
        "Cancel Orders == 41": op.get("total_cancel_orders") == 41,
        "Active Staff == 61": op.get("active_staff") == 61,
        "Penugasan == 1022": op.get("total_staff_assignments") == 1022,
        "Unique Customers == 343": op.get("total_customers") == 343,
        "Total Cash == 57821000": int(fin.get("total_cash", 0)) == 57821000,
        "Potongan Admin == 10090700": int(fin.get("total_admin_fee", 0)) == 10090700,
        "Uang Freelance == 45009300": int(fin.get("total_freelancer_payment", 0)) == 45009300,
        "Biaya Mobil == 6505000": int(fin.get("total_car_cost", 0)) == 6505000,
    }
    for label, status in checks.items():
        print(f"[{'LULUS' if status else 'CEK'}] {label}")


if __name__ == "__main__":
    main()