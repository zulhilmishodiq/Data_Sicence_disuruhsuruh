"""Halaman Interactive Analisis."""

from datetime import date
import altair as alt
import pandas as pd
import streamlit as st
from services.business_insights import format_rupiah_compact
from services.dashboard_analytics import get_dashboard_overview
from services.interactive_analytics import run_interactive_filter
from services.preprocessing import load_and_merge_datasets
from views.ui_helpers import (
    BASE_DIR,
    SERVICE_COLOR_DOMAIN,
    SERVICE_COLOR_RANGE,
    render_brand_header,
    render_kpi_card,
)

ACTIVE_DIR = BASE_DIR / "data" / "active"

files = (
    sorted([p for p in ACTIVE_DIR.iterdir() if p.is_file() and p.suffix.lower() in {".xlsx", ".xls", ".csv"}])
    if ACTIVE_DIR.exists()
    else []
)

render_brand_header(
    "Interactive Analisis",
    "Eksplorasi dinamis berdasarkan bulan, tanggal, layanan, mitra, dan wilayah.",
    width=250,
)

if not files:
    st.warning("Belum ada dataset aktif.")
    st.stop()

df_all = load_and_merge_datasets(files)
opts = get_dashboard_overview(df_all)["filter_options"]

with st.sidebar:
    st.header("Parameter Filter")
    sel_month = st.selectbox("Bulan", ["Semua"] + opts.get("months", []))
    use_dt = st.checkbox("Filter Rentang Tanggal")
    start_d = end_d = None
    dr = opts.get("date_range", {})
    if use_dt and dr.get("min_date") and dr.get("max_date"):
        mn, mx = date.fromisoformat(dr["min_date"]), date.fromisoformat(dr["max_date"])
        picked = st.date_input("Rentang Tanggal", value=(mn, mx), min_value=mn, max_value=mx)
        if isinstance(picked, tuple) and len(picked) == 2:
            start_d, end_d = picked[0].isoformat(), picked[1].isoformat()
    sel_svc = st.selectbox("Jenis Layanan", ["Semua"] + opts.get("service_types", []))
    sel_staff = st.selectbox("Nama Mitra", ["Semua"] + opts.get("staff_names", []))
    sel_area = st.text_input("Kata Kunci Wilayah (Pickup / Stopover / Delivery)", placeholder="Contoh: Sempaja")
    limit_rows = st.slider("Maksimal Baris Tabel", 20, 500, 100, 20)

staff_filter = None if sel_staff == "Semua" else sel_staff
month_filter = None if sel_month == "Semua" else sel_month
res = run_interactive_filter(
    df=df_all,
    month=month_filter,
    start_date=start_d,
    end_date=end_d,
    service_type=None if sel_svc == "Semua" else sel_svc,
    staff_name=staff_filter,
    area=sel_area.strip() or None,
    limit_rows=limit_rows,
)

if res.get("status") == "empty":
    st.warning(res.get("message", "Tidak ada data sesuai filter."))
    st.stop()

op = res["kpi"]["operational"]
fin = res["kpi"]["financial"]
delta = res["delta"]
charts = res["charts"]

st.caption(
    f"Baris terfilter: **{res['total_records']:,}** "
    f"(delta {delta['records_diff']:+,} vs Semua Data • selisih pemasukan {format_rupiah_compact(delta['cash_diff'])})"
)

c1, c2, c3, c4 = st.columns(4)
with c1:
    render_kpi_card("Pesanan Selesai", f"{op['total_completed_orders']:,}", f"Delta {delta['completed_diff']:+,}")
with c2:
    render_kpi_card("Pesanan Batal", f"{op['total_cancel_orders']}", f"Rasio batal {op['cancel_rate_pct']}%")
with c3:
    render_kpi_card("Penugasan Mitra", f"{op['total_staff_assignments']:,}", f"{op['active_staff']} mitra aktif")
with c4:
    render_kpi_card("Pelanggan Aktif", f"{op['total_customers_completed']:,}", "Pesanan selesai")

f1, f2, f3, f4 = st.columns(4)
with f1:
    render_kpi_card("Pemasukan Masuk", format_rupiah_compact(fin["total_cash"]), "Total cash terfilter")
with f2:
    render_kpi_card("Potongan Admin", format_rupiah_compact(fin["total_admin_fee"]), "Komisi tercatat")
with f3:
    render_kpi_card("Bayaran Mitra", format_rupiah_compact(fin["total_freelancer_payment"]), "Honor petugas")
with f4:
    render_kpi_card("Biaya Mobil", format_rupiah_compact(fin["total_car_cost"]), "Operasional armada")

st.markdown('<div class="block-spacer"></div>', unsafe_allow_html=True)

g1, g2, g3 = st.columns(3)
with g1:
    st.markdown("**Tren Harian**")
    df_t = pd.DataFrame(charts.get("daily_trend", []))
    if not df_t.empty:
        df_t["dt"] = pd.to_datetime(df_t["date"])
        st.altair_chart(
            alt.Chart(df_t)
            .mark_line(point=True, color="#f97316")
            .encode(
                x=alt.X("dt:T", title=None, axis=alt.Axis(format="%d %b", labelAngle=0, tickCount=5)),
                y=alt.Y("orders:Q", title=None),
            )
            .properties(height=255),
            use_container_width=True,
        )

with g2:
    st.markdown("**Distribusi Layanan**")
    df_s = pd.DataFrame(charts.get("service_distribution", []))
    if not df_s.empty:
        bars_s = (
            alt.Chart(df_s)
            .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6)
            .encode(
                x=alt.X("service_type:N", title=None, axis=alt.Axis(labelAngle=0, labelLimit=110)),
                y=alt.Y("orders:Q", title=None),
                color=alt.Color(
                    "service_type:N",
                    scale=alt.Scale(domain=SERVICE_COLOR_DOMAIN, range=SERVICE_COLOR_RANGE),
                    legend=None,
                ),
            )
        )
        txt_s = (
            alt.Chart(df_s)
            .mark_text(dy=14, fontSize=10, fontWeight="bold", color="#ffffff")
            .encode(x="service_type:N", y="orders:Q", text="orders:Q")
        )
        st.altair_chart((bars_s + txt_s).properties(height=255), use_container_width=True)

with g3:
    st.markdown("**Penugasan Mitra Teratas**")
    df_st = pd.DataFrame(charts.get("top_staff", []))
    if not df_st.empty:
        bars_st = (
            alt.Chart(df_st)
            .mark_bar(cornerRadiusTopRight=6, cornerRadiusBottomRight=6)
            .encode(
                y=alt.Y("staff_name:N", sort="-x", title=None),
                x=alt.X("assignments:Q", title=None),
                color=alt.Color("assignments:Q", scale=alt.Scale(range=["#1e3a5f", "#38bdf8"]), legend=None),
            )
        )
        txt_st = (
            alt.Chart(df_st)
            .mark_text(dx=-18, fontSize=10, fontWeight="bold", color="#ffffff")
            .encode(y=alt.Y("staff_name:N", sort="-x"), x="assignments:Q", text="assignments:Q")
        )
        st.altair_chart((bars_st + txt_st).properties(height=255), use_container_width=True)

with st.expander("Insight Otomatis untuk Hasil Filter Ini", expanded=True):
    for ins in res.get("business_insights", []):
        st.markdown(f'<div class="insight-card">{ins}</div>', unsafe_allow_html=True)

st.markdown('<div class="block-spacer"></div>', unsafe_allow_html=True)

st.subheader("📋 Rincian Transaksi Terfilter")
df_rec = pd.DataFrame(res.get("records", []))
if not df_rec.empty:
    st.download_button(
        "Unduh CSV Hasil Filter",
        df_rec.to_csv(index=False).encode("utf-8"),
        "disuruhsuruh_filtered.csv",
        "text/csv",
    )
    st.dataframe(
        df_rec.fillna("-"),
        use_container_width=True,
        hide_index=True,
        column_config={
            "cash": st.column_config.NumberColumn("Pemasukan (Rp)", format="Rp %d"),
            "admin_fee": st.column_config.NumberColumn("Admin (Rp)", format="Rp %d"),
            "freelancer_payment": st.column_config.NumberColumn("Mitra (Rp)", format="Rp %d"),
            "car_cost": st.column_config.NumberColumn("Mobil (Rp)", format="Rp %d"),
        },
    )