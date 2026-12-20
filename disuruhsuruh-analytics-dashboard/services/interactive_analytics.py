"""
Logika penyaringan dinamis dan agregasi reaktif untuk Interactive Analisis.
"""

from __future__ import annotations
import pandas as pd
from services.dashboard_analytics import calculate_kpis, build_charts_data
from services.business_insights import generate_business_insights, format_rupiah_compact


def run_interactive_filter(
    df: pd.DataFrame,
    month: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    service_type: str | None = None,
    staff_name: str | None = None,
    area: str | None = None,
    limit_rows: int = 100,
) -> dict:
    if df is None or df.empty:
        return {"status": "empty", "message": "Dataset aktif kosong.", "total_records": 0}

    base_kpi = calculate_kpis(df)
    filtered = df.copy()

    if month and "source_file" in filtered.columns:
        filtered = filtered[filtered["source_file"] == month]

    if (start_date or end_date) and "order_date" in filtered.columns:
        dt = pd.to_datetime(filtered["order_date"], errors="coerce")
        if start_date:
            filtered = filtered[dt >= pd.to_datetime(start_date)]
            dt = pd.to_datetime(filtered["order_date"], errors="coerce")
        if end_date:
            filtered = filtered[dt <= pd.to_datetime(end_date)]

    if service_type and "service_type" in filtered.columns:
        filtered = filtered[filtered["service_type"].astype(str).str.strip() == service_type]

    if staff_name and "staff_name" in filtered.columns:
        filtered = filtered[filtered["staff_name"].astype(str).str.strip() == staff_name]

    if area:
        kw = area.strip().lower()
        cols = [c for c in ["pickup_area", "stopover_area", "delivery_area"] if c in filtered.columns]
        if cols:
            mask = pd.Series(False, index=filtered.index)
            for c in cols:
                mask = mask | filtered[c].fillna("").astype(str).str.lower().str.contains(kw, regex=False)
            filtered = filtered[mask]

    if filtered.empty:
        return {
            "status": "empty",
            "message": "Tidak ada transaksi yang cocok dengan kombinasi filter yang dipilih.",
            "total_records": 0,
        }

    kpi = calculate_kpis(filtered)
    charts = build_charts_data(filtered)
    insights = generate_business_insights(filtered,
        is_filtered=True,
        staff_filter=staff_name,
        month_filter=month,
        start_date=start_date,
        end_date=end_date,
    )

    if staff_name:
        op_f = kpi["operational"]
        fin_f = kpi["financial"]
        staff_line = (
            f"Mitra <strong>{staff_name}</strong> menangani <strong>{op_f['total_staff_assignments']:,} penugasan</strong> "
            f"({op_f['total_completed_orders']:,} pesanan selesai) dengan pemasukan "
            f"<strong>{format_rupiah_compact(fin_f['total_cash'])}</strong> pada filter ini."
        )
        insights = [staff_line] + [x for x in insights if "mitra paling sibuk" not in x.lower()]

    delta = {
        "records_diff": int(len(filtered) - len(df)),
        "completed_diff": int(kpi["operational"]["total_completed_orders"] - base_kpi["operational"]["total_completed_orders"]),
        "cash_diff": float(kpi["financial"]["total_cash"] - base_kpi["financial"]["total_cash"]),
    }

    preview_cols = [
        c
        for c in [
            "order_date",
            "source_file",
            "order_id",
            "customer_id",
            "staff_name",
            "service_type",
            "cash",
            "admin_fee",
            "freelancer_payment",
            "car_cost",
            "pickup_area",
            "delivery_area",
        ]
        if c in filtered.columns
    ]
    preview_df = filtered[preview_cols].head(int(limit_rows)).copy()
    if "order_date" in preview_df.columns:
        preview_df["order_date"] = pd.to_datetime(preview_df["order_date"], errors="coerce").dt.strftime("%Y-%m-%d")

    return {
        "status": "ok",
        "total_records": int(len(filtered)),
        "base_total_records": int(len(df)),
        "delta": delta,
        "kpi": kpi,
        "charts": charts,
        "business_insights": insights,
        "records": preview_df.to_dict(orient="records"),
    }