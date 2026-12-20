"""
Agregasi analitik utama untuk Dashboard Analisis DisuruhSuruh.

Catatan:
- Menyimpan seluruh metrik existing agar kompatibel dengan pemanggil lama.
- Menambahkan: net margin bulanan, pelanggan baru vs berulang, AOV/median per layanan,
  workload vs efisiensi mitra, serta penyaringan 'Tidak Terdeteksi' khusus layer grafik.
"""

from __future__ import annotations
import numpy as np
import pandas as pd
from services.business_insights import generate_business_insights

HIDDEN_SERVICE_LABELS = {"tidak terdeteksi", "unknown", "nan", "none", ""}


def _clean_customer_series(df: pd.DataFrame) -> pd.Series:
    if df.empty or "customer_id" not in df.columns:
        return pd.Series(dtype="string")
    s = df["customer_id"].dropna().astype(str).str.strip().str.upper()
    return s[~s.isin({"", "-", "NONE", "NAN"})]


def calculate_kpis(df: pd.DataFrame) -> dict:
    if df is None or df.empty:
        return {
            "operational": {
                "total_completed_orders": 0,
                "total_cancel_orders": 0,
                "cancel_rate_pct": 0.0,
                "active_staff": 0,
                "total_staff_assignments": 0,
                "total_customers_completed": 0,
                "new_customers": 0,
                "returning_customers": 0,
            },
            "financial": {
                "total_cash": 0.0,
                "total_admin_fee": 0.0,
                "total_freelancer_payment": 0.0,
                "total_car_cost": 0.0,
                "net_after_payouts": 0.0,
            },
        }

    completed = df[~df["is_cancel"]].copy()
    canceled = df[df["is_cancel"]].copy()

    order_col = "unique_order_key" if "unique_order_key" in df.columns else "order_id"
    comp_orders = int(completed[order_col].dropna().nunique()) if not completed.empty else 0
    cancel_orders = int(canceled[order_col].dropna().nunique()) if not canceled.empty else 0
    denom = comp_orders + cancel_orders
    cancel_rate_pct = round((cancel_orders / denom) * 100, 2) if denom > 0 else 0.0

    staff_series = (
        completed["staff_name"].dropna().astype(str).str.strip()
        if (not completed.empty and "staff_name" in completed.columns)
        else pd.Series(dtype="string")
    )
    staff_series = staff_series[staff_series != ""]

    cust_series = _clean_customer_series(completed)
    unique_cust_count = int(cust_series.nunique())
    cust_counts = cust_series.value_counts()
    returning_customers = int((cust_counts >= 2).sum())
    new_customers = int((cust_counts == 1).sum())

    total_cash = float(completed["cash"].sum()) if not completed.empty else 0.0
    total_admin = float(completed["admin_fee"].sum()) if (not completed.empty and "admin_fee" in completed.columns) else 0.0
    total_freelance = (
        float(completed["freelancer_payment"].sum())
        if (not completed.empty and "freelancer_payment" in completed.columns)
        else 0.0
    )
    total_car = float(completed["car_cost"].sum()) if (not completed.empty and "car_cost" in completed.columns) else 0.0
    net_after_payouts = total_cash - total_freelance - total_car

    return {
        "operational": {
            "total_completed_orders": comp_orders,
            "total_cancel_orders": cancel_orders,
            "cancel_rate_pct": cancel_rate_pct,
            "active_staff": int(staff_series.nunique()),
            "total_staff_assignments": int(len(completed)),
            "total_customers_completed": unique_cust_count,
            "new_customers": new_customers,
            "returning_customers": returning_customers,
        },
        "financial": {
            "total_cash": total_cash,
            "total_admin_fee": total_admin,
            "total_freelancer_payment": total_freelance,
            "total_car_cost": total_car,
            "net_after_payouts": net_after_payouts,
        },
    }


def _top_areas_with_metrics(completed: pd.DataFrame, all_df: pd.DataFrame, col: str, top_n: int = 10) -> list[dict]:
    if completed.empty or col not in completed.columns:
        return []
    work_c = completed.copy()
    work_c["_area"] = work_c[col].fillna("").astype(str).str.strip()
    work_c = work_c[work_c["_area"] != ""]
    if work_c.empty:
        return []

    total_area_rows = max(int(len(work_c)), 1)
    grp = work_c.groupby("_area").agg(
        count=("_area", "count"),
        avg_cash=("cash", "mean"),
    )

    # Hitung cancel rate terkait area pada dataset keseluruhan bila tersedia
    cancel_rates = {}
    if not all_df.empty and col in all_df.columns:
        work_a = all_df.copy()
        work_a["_area"] = work_a[col].fillna("").astype(str).str.strip()
        a_grp = work_a.groupby("_area")["is_cancel"].mean() * 100
        cancel_rates = a_grp.to_dict()

    grp = grp.sort_values("count", ascending=False).head(top_n)
    out = []
    for area_name, row in grp.iterrows():
        cnt = int(row["count"])
        out.append(
            {
                "Area": area_name,
                "Jumlah": cnt,
                "Persentase": round((cnt / total_area_rows) * 100, 1),
                "avg_cash": float(row["avg_cash"] or 0.0),
                "cancel_rate_pct": round(float(cancel_rates.get(area_name, 0.0)), 2),
            }
        )
    return out


def build_charts_data(df: pd.DataFrame) -> dict:
    if df is None or df.empty:
        return {
            "monthly_comparison": [],
            "daily_trend": [],
            "service_distribution": [],
            "top_staff": [],
            "staff_efficiency": [],
            "top_areas": {"pickup": [], "delivery": []},
        }

    completed = df[~df["is_cancel"]].copy()
    order_col = "unique_order_key" if "unique_order_key" in df.columns else "order_id"

    # 1. Perbandingan & komposisi keuangan bulanan (kronologis)
    monthly_rows = []
    if not completed.empty and {"period_key", "source_file"}.issubset(completed.columns):
        m_grp = (
            completed.groupby(["period_key", "source_file"], dropna=True)
            .agg(
                orders=(order_col, "nunique"),
                cash=("cash", "sum"),
                admin_fee=("admin_fee", "sum"),
                freelancer_payment=("freelancer_payment", "sum"),
                car_cost=("car_cost", "sum"),
            )
            .reset_index()
            .sort_values("period_key")
        )
        for _, r in m_grp.iterrows():
            cash_v = float(r["cash"])
            admin_v = float(r["admin_fee"])
            free_v = float(r["freelancer_payment"])
            car_v = float(r["car_cost"])
            monthly_rows.append(
                {
                    "period_key": str(r["period_key"]),
                    "month": str(r["source_file"]),
                    "orders": int(r["orders"]),
                    "cash": cash_v,
                    "admin_fee": admin_v,
                    "freelancer_payment": free_v,
                    "car_cost": car_v,
                    "net_after_payouts": cash_v - free_v - car_v,
                }
            )

    # 2. Tren harian
    daily_rows = []
    if not completed.empty and "order_date" in completed.columns:
        d_df = completed.dropna(subset=["order_date"]).copy()
        if not d_df.empty:
            d_df["date_str"] = pd.to_datetime(d_df["order_date"]).dt.strftime("%Y-%m-%d")
            d_grp = d_df.groupby("date_str").agg(orders=(order_col, "nunique"), cash=("cash", "sum")).reset_index()
            daily_rows = [
                {"date": r["date_str"], "orders": int(r["orders"]), "cash": float(r["cash"])}
                for _, r in d_grp.iterrows()
            ]

    # 3. Distribusi layanan (sembunyikan 'Tidak Terdeteksi' khusus visualisasi chart)
    service_rows = []
    if not completed.empty and "service_type" in completed.columns:
        s_df = completed.copy()
        s_df["_svc"] = s_df["service_type"].fillna("").astype(str).str.strip()
        s_df = s_df[~s_df["_svc"].str.lower().isin(HIDDEN_SERVICE_LABELS)]
        if not s_df.empty:
            s_grp = s_df.groupby("_svc").agg(
                orders=(order_col, "nunique"),
                cash=("cash", "sum"),
                aov=("cash", "mean"),
                median_cash=("cash", "median"),
            )
            s_grp = s_grp.sort_values("orders", ascending=False)
            for svc_name, r in s_grp.iterrows():
                service_rows.append(
                    {
                        "service_type": svc_name,
                        "orders": int(r["orders"]),
                        "cash": float(r["cash"]),
                        "aov": float(r["aov"] or 0.0),
                        "median_cash": float(r["median_cash"] or 0.0),
                    }
                )

    # 4. Top mitra & workload vs efisiensi
    staff_rows = []
    efficiency_rows = []
    if "staff_name" in df.columns:
        st_all = df.copy()
        st_all["_staff"] = st_all["staff_name"].fillna("").astype(str).str.strip()
        st_all = st_all[st_all["_staff"] != ""]
        if not st_all.empty:
            grp_all = st_all.groupby("_staff").agg(
                total_rows=("_staff", "count"),
                cancel_rows=("is_cancel", "sum"),
            )
            comp_staff = completed.copy() if not completed.empty else pd.DataFrame(columns=df.columns)
            comp_staff["_staff"] = comp_staff["staff_name"].fillna("").astype(str).str.strip() if not comp_staff.empty else ""
            grp_comp = (
                comp_staff[comp_staff["_staff"] != ""].groupby("_staff").agg(
                    assignments=("_staff", "count"),
                    cash=("cash", "sum"),
                )
                if not comp_staff.empty
                else pd.DataFrame(columns=["assignments", "cash"])
            )
            merged_st = grp_all.join(grp_comp, how="left").fillna(0)
            merged_st["cancel_rate_pct"] = np.where(
                merged_st["total_rows"] > 0,
                (merged_st["cancel_rows"] / merged_st["total_rows"]) * 100,
                0.0,
            )
            top_st = merged_st.sort_values("assignments", ascending=False).head(10)
            staff_rows = [
                {
                    "staff_name": idx,
                    "assignments": int(r["assignments"]),
                    "cash": float(r["cash"]),
                    "cancel_rate_pct": round(float(r["cancel_rate_pct"]), 2),
                }
                for idx, r in top_st.iterrows()
            ]
            eff_st = merged_st[merged_st["total_rows"] >= 3].sort_values("cash", ascending=False).head(15)
            efficiency_rows = [
                {
                    "Mitra": idx,
                    "Penugasan": int(r["assignments"]),
                    "Cash": float(r["cash"]),
                    "Tingkat Batal (%)": round(float(r["cancel_rate_pct"]), 2),
                }
                for idx, r in eff_st.iterrows()
            ]

    return {
        "monthly_comparison": monthly_rows,
        "daily_trend": daily_rows,
        "service_distribution": service_rows,
        "top_staff": staff_rows,
        "staff_efficiency": efficiency_rows,
        "top_areas": {
            "pickup": _top_areas_with_metrics(completed, df, "pickup_area", top_n=10),
            "delivery": _top_areas_with_metrics(completed, df, "delivery_area", top_n=10),
        },
    }


def get_dashboard_overview(df: pd.DataFrame) -> dict:
    kpi = calculate_kpis(df)
    charts = build_charts_data(df)
    insights = generate_business_insights(df, is_filtered=False)

    months = (
        sorted(df["source_file"].dropna().unique().tolist())
        if (df is not None and not df.empty and "source_file" in df.columns)
        else []
    )
    service_types = (
        sorted(
            [
                s
                for s in df["service_type"].dropna().astype(str).str.strip().unique().tolist()
                if s.lower() not in HIDDEN_SERVICE_LABELS
            ]
        )
        if (df is not None and not df.empty and "service_type" in df.columns)
        else []
    )
    staff_names = (
        sorted(
            [
                s
                for s in df["staff_name"].dropna().astype(str).str.strip().unique().tolist()
                if s != ""
            ]
        )
        if (df is not None and not df.empty and "staff_name" in df.columns)
        else []
    )

    min_date = max_date = None
    if df is not None and not df.empty and "order_date" in df.columns:
        valid_dates = pd.to_datetime(df["order_date"], errors="coerce").dropna()
        if not valid_dates.empty:
            min_date = valid_dates.min().date().isoformat()
            max_date = valid_dates.max().date().isoformat()

    return {
        "overview_kpi": kpi,
        "charts": charts,
        "business_insights": insights,
        "filter_options": {
            "months": months,
            "service_types": service_types,
            "staff_names": staff_names,
            "date_range": {"min_date": min_date, "max_date": max_date},
        },
    }