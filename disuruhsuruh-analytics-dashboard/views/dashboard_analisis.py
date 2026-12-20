"""Halaman Dashboard Analisis (Overview)."""

import altair as alt
import pandas as pd
import pydeck as pdk
import streamlit as st
from services.business_insights import format_rupiah_compact
from services.dashboard_analytics import get_dashboard_overview
from services.preprocessing import load_and_merge_datasets
from views.ui_helpers import (
    BASE_DIR,
    SERVICE_COLOR_DOMAIN,
    SERVICE_COLOR_RANGE,
    format_jt_label,
    render_brand_header,
    render_kpi_card,
)

ACTIVE_DIR = BASE_DIR / "data" / "active"

AREA_COORDS = {
    "lambung": (-0.4948, 117.1436),
    "suryanata": (-0.4832, 117.1194),
    "sempaja": (-0.4535, 117.1525),
}

# Dua shade per komponen (bulan ke-1 lebih terang, bulan ke-2 lebih gelap).
MONTH_SHADE_MAP = {
    ("cash", 0): "#f87171",
    ("cash", 1): "#b91c1c",
    ("freelancer_payment", 0): "#60a5fa",
    ("freelancer_payment", 1): "#1d4ed8",
    ("car_cost", 0): "#fb923c",
    ("car_cost", 1): "#c2410c",
    ("admin_fee", 0): "#2dd4bf",
    ("admin_fee", 1): "#0f766e",
}

COMPONENT_ORDER = ["cash", "freelancer_payment", "car_cost", "admin_fee"]
COMPONENT_LABELS = {
    "cash": "Pemasukan Masuk",
    "freelancer_payment": "Bayaran Mitra",
    "car_cost": "Biaya Mobil",
    "admin_fee": "Potongan Admin",
}


def section_title(icon: str, text: str) -> None:
    st.markdown('<div class="block-spacer"></div>', unsafe_allow_html=True)
    st.markdown(f'<div class="section-header"><span>{icon}</span><span>{text}</span></div>', unsafe_allow_html=True)


files = (
    sorted([p for p in ACTIVE_DIR.iterdir() if p.is_file() and p.suffix.lower() in {".xlsx", ".xls", ".csv"}])
    if ACTIVE_DIR.exists()
    else []
)

render_brand_header(
    "Dashboard Analisis (Overview)",
    "Ringkasan performa operasional, keuangan, mitra, dan wilayah.",
    width=250,
)

if not files:
    st.warning("Belum ada dataset aktif.")
    st.stop()

overview = get_dashboard_overview(load_and_merge_datasets(files))
op = overview["overview_kpi"]["operational"]
fin = overview["overview_kpi"]["financial"]
charts = overview["charts"]

section_title("📊", "Ringkasan Operasional & Keuangan")
c1, c2, c3, c4 = st.columns(4)
with c1:
    render_kpi_card("Pesanan Selesai", f"{op['total_completed_orders']:,}", "Status selesai")
with c2:
    render_kpi_card("Pesanan Batal", f"{op['total_cancel_orders']}", f"Rasio batal {op['cancel_rate_pct']}%")
with c3:
    render_kpi_card("Mitra Aktif / Penugasan", f"{op['active_staff']} / {op['total_staff_assignments']:,}", "Beban kerja tim")
with c4:
    render_kpi_card(
        "Pelanggan Aktif",
        f"{op['total_customers_completed']:,}",
        f"Baru {op['new_customers']} • Berulang {op['returning_customers']}",
    )

f1, f2, f3, f4 = st.columns(4)
with f1:
    render_kpi_card(
        "Pemasukan Masuk",
        format_rupiah_compact(fin["total_cash"]),
        f"Sisa mitra/mobil {format_rupiah_compact(fin['net_after_payouts'])}",
    )
with f2:
    render_kpi_card("Potongan Admin", format_rupiah_compact(fin["total_admin_fee"]), "Komisi tercatat")
with f3:
    render_kpi_card("Bayaran Mitra", format_rupiah_compact(fin["total_freelancer_payment"]), "Honor petugas")
with f4:
    render_kpi_card("Biaya Mobil", format_rupiah_compact(fin["total_car_cost"]), "Operasional armada")

section_title("💡", "Ringkasan Business Insights")
for ins in overview.get("business_insights", []):
    st.markdown(f'<div class="insight-card">{ins}</div>', unsafe_allow_html=True)

section_title("📅", "Komposisi Keuangan Bulanan & Tren Harian")
df_m = pd.DataFrame(charts.get("monthly_comparison", []))
col_m1, col_m2 = st.columns(2)

with col_m1:
    st.markdown("**Komposisi Pemasukan vs Pembayaran per Bulan**")
    if not df_m.empty:
        df_m_sorted = df_m.sort_values("period_key").reset_index(drop=True)
        months_sorted = df_m_sorted["month"].tolist()
        month_idx_map = {m: i for i, m in enumerate(months_sorted)}

        melted = df_m_sorted.melt(
            id_vars=["month", "period_key"],
            value_vars=COMPONENT_ORDER,
            var_name="kode",
            value_name="Nilai",
        )
        melted["Komponen"] = melted["kode"].map(COMPONENT_LABELS)
        melted["m_idx"] = melted["month"].map(month_idx_map)
        melted["warna"] = melted.apply(
            lambda r: MONTH_SHADE_MAP.get((r["kode"], int(r["m_idx"]) % 2), "#38bdf8"),
            axis=1,
        )
        melted["label_dalam"] = melted["Nilai"].apply(format_jt_label)

        y_jt_axis = alt.Axis(labelExpr="datum.value == 0 ? '0' : (datum.value / 1000000) + 'jt'")
        bars_m = (
            alt.Chart(melted)
            .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x=alt.X("Komponen:N", sort=[COMPONENT_LABELS[k] for k in COMPONENT_ORDER], title=None, axis=alt.Axis(labels=False, ticks=False)),
                y=alt.Y("Nilai:Q", title=None, axis=y_jt_axis),
                color=alt.Color("warna:N", scale=None, legend=None),
                xOffset="month:N",
                tooltip=["month", "Komponen", alt.Tooltip("Nilai:Q", format=",.0f")],
            )
        )
        # Label nilai di dalam ujung atas bar.
        txt_m = (
            alt.Chart(melted)
            .mark_text(dy=14, fontSize=9.5, fontWeight="bold", color="#ffffff")
            .encode(
                x=alt.X("Komponen:N", sort=[COMPONENT_LABELS[k] for k in COMPONENT_ORDER]),
                y=alt.Y("Nilai:Q"),
                xOffset="month:N",
                text="label_dalam:N",
            )
        )
        st.altair_chart((bars_m + txt_m).properties(height=285), use_container_width=True)

        # Label 4 komponen sejajar dengan 4 kelompok bar + keterangan shade bulan.
        c_lbl = st.columns(4)
        for idx, k in enumerate(COMPONENT_ORDER):
            with c_lbl[idx]:
                st.markdown(
                    f"<div style='text-align:center;font-size:0.82rem;color:#e5e7eb;'>{COMPONENT_LABELS[k]}</div>",
                    unsafe_allow_html=True,
                )
        shade_info = " • ".join(
            f"{m} ({'lebih terang' if i % 2 == 0 else 'lebih gelap'})"
            for i, m in enumerate(months_sorted)
        )
        st.markdown(f'<div class="legend-strip">Nuansa bulan: <strong>{shade_info}</strong></div>', unsafe_allow_html=True)

with col_m2:
    st.markdown("**Tren Pesanan Selesai Harian**")
    df_d = pd.DataFrame(charts.get("daily_trend", []))
    if not df_d.empty:
        df_d["dt"] = pd.to_datetime(df_d["date"])
        ch_d = (
            alt.Chart(df_d)
            .mark_line(point=True, color="#f97316", strokeWidth=2.4)
            .encode(
                x=alt.X("dt:T", title=None, axis=alt.Axis(format="%d %b", labelAngle=0, tickCount=7)),
                y=alt.Y("orders:Q", title=None),
                tooltip=[alt.Tooltip("dt:T", format="%Y-%m-%d", title="Tanggal"), "orders"],
            )
            .properties(height=335)
        )
        st.altair_chart(ch_d, use_container_width=True)

section_title("🧩", "Volume vs Pemasukan per Layanan")
df_s = pd.DataFrame(charts.get("service_distribution", []))
c_s1, c_s2 = st.columns(2)

with c_s1:
    st.markdown("**Volume Pesanan per Layanan**")
    if not df_s.empty:
        df_donut = df_s.sort_values("orders", ascending=False).reset_index(drop=True).copy()
        df_donut["orders_lbl"] = df_donut["orders"].apply(lambda v: f"{int(v):,}")

        # 1. Cincin donat ber-border (lebih tebal supaya angka 47 & 60 muat di dalam)
        arc = (
            alt.Chart(df_donut)
            .mark_arc(
                innerRadius=42,
                outerRadius=126,
                stroke="#11161d",
                strokeWidth=2.5,
            )
            .encode(
                theta=alt.Theta("orders:Q", stack=True),
                order=alt.Order("orders:Q", sort="descending"),
                color=alt.Color(
                    "service_type:N",
                    scale=alt.Scale(domain=SERVICE_COLOR_DOMAIN, range=SERVICE_COLOR_RANGE),
                    legend=None,
                ),
                tooltip=[
                    alt.Tooltip("service_type:N", title="Layanan"),
                    alt.Tooltip("orders:Q", title="Pesanan", format=","),
                ],
            )
        )

        # 2. Label di dalam cincin dengan titik tengah polar dari transform Vega-Lite
        #    (menghindari bug overlap/geser pada irisan kecil 47 & 60).
        lbl_inside = (
            alt.Chart(df_donut)
            .transform_window(
                cum_orders="sum(orders)",
                total_orders="sum(orders)",
                sort=[alt.SortField("orders", order="descending")],
                frame=[None, 0],
            )
            .transform_calculate(
                prev_orders="datum.cum_orders - datum.orders",
                mid_angle="((datum.prev_orders + datum.orders / 2) / datum.total_orders) * 2 * PI",
                # Geser sedikit ke arah outerRadius untuk irisan sempit agar tidak mepet lubang tengah
                r_pos="datum.orders / datum.total_orders < 0.08 ? 104 : 84",
                x_pos="datum.r_pos * sin(datum.mid_angle)",
                y_pos="-datum.r_pos * cos(datum.mid_angle)",
            )
            .mark_text(
                fontSize=10.5,
                fontWeight="bold",
                color="#ffffff",
                align="center",
                baseline="middle",
            )
            .encode(
                x=alt.X("x_pos:Q", scale=alt.Scale(domain=[-135, 135]), axis=None),
                y=alt.Y("y_pos:Q", scale=alt.Scale(domain=[-135, 135]), axis=None),
                text="orders_lbl:N",
                tooltip=[
                    alt.Tooltip("service_type:N", title="Layanan"),
                    alt.Tooltip("orders:Q", title="Pesanan", format=","),
                ],
            )
        )

        # Catatan: di Altair v6, layer `arc` (polar) + `lbl_inside` (x/y) bisa bentrok saat di-layer.
        # Jika muncul SchemaValidationError / tampilan kosong, pakai `arc` saja + `mark_text(radius=84)`
        # di bawah ini sebagai fallback:
        st.altair_chart(
            (
                arc
                + alt.Chart(df_donut)
                .mark_text(radius=84, fontSize=10.5, fontWeight="bold", color="#ffffff")
                .encode(
                    theta=alt.Theta("orders:Q", stack=True),
                    order=alt.Order("orders:Q", sort="descending"),
                    text="orders_lbl:N",
                )
            )
            .properties(height=295)
            .configure_view(stroke=None),
            use_container_width=True,
        )

        # Legenda warna 2 kolom di bawah
        color_lookup = dict(zip(SERVICE_COLOR_DOMAIN, SERVICE_COLOR_RANGE))
        cols_leg = st.columns(2)
        for i, (_, r) in enumerate(df_donut.iterrows()):
            svc = r["service_type"]
            hex_c = color_lookup.get(svc, "#f97316")
            with cols_leg[i % 2]:
                st.markdown(
                    f'<div style="display:flex;align-items:center;gap:8px;padding:3px 0;font-size:0.86rem;color:#e5e7eb;">'
                    f'<span style="width:11px;height:11px;border-radius:3px;background:{hex_c};flex-shrink:0;"></span>'
                    f'<span>{svc}</span>'
                    f"</div>",
                    unsafe_allow_html=True,
                )

with c_s2:
    st.markdown("**Pemasukan Masuk per Layanan**")
    if not df_s.empty:
        df_s_cash = df_s.copy()
        df_s_cash["cash_lbl"] = df_s_cash["cash"].apply(format_jt_label)
        y_svc_jt = alt.Axis(labelExpr="datum.value == 0 ? '0' : (datum.value / 1000000) + 'jt'")
        bars_sc = (
            alt.Chart(df_s_cash)
            .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6)
            .encode(
                x=alt.X("service_type:N", title=None, axis=alt.Axis(labelAngle=0, labelLimit=130)),
                y=alt.Y("cash:Q", title=None, axis=y_svc_jt),
                color=alt.Color(
                    "service_type:N",
                    scale=alt.Scale(domain=SERVICE_COLOR_DOMAIN, range=SERVICE_COLOR_RANGE),
                    legend=None,
                ),
                tooltip=["service_type", alt.Tooltip("cash:Q", format=",.0f"), alt.Tooltip("median_cash:Q", format=",.0f", title="Median")],
            )
        )
        txt_sc = (
            alt.Chart(df_s_cash)
            .mark_text(dy=16, fontSize=11, fontWeight="bold", color="#ffffff")
            .encode(x="service_type:N", y="cash:Q", text="cash_lbl:N")
        )
        st.altair_chart((bars_sc + txt_sc).properties(height=310), use_container_width=True)

section_title("👥", "Beban Kerja vs Efisiensi Mitra")
df_eff = pd.DataFrame(charts.get("staff_efficiency", []))
col_e1, col_e2 = st.columns([2, 1])
with col_e1:
    if not df_eff.empty:
        y_eff_jt = alt.Axis(labelExpr="datum.value == 0 ? '0' : (datum.value / 1000000) + 'jt'")
        scatter = (
            alt.Chart(df_eff)
            .mark_circle(size=140, opacity=0.85)
            .encode(
                x=alt.X("Penugasan:Q", title=None),
                y=alt.Y("Cash:Q", title=None, axis=y_eff_jt),
                color=alt.Color("Tingkat Batal (%):Q", scale=alt.Scale(scheme="reds"), legend=None),
                tooltip=["Mitra", "Penugasan", alt.Tooltip("Cash:Q", format=",.0f"), "Tingkat Batal (%)"],
            )
            .properties(height=300)
        )
        st.altair_chart(scatter, use_container_width=True)
with col_e2:
    st.markdown("**Pelanggan Baru vs Berulang**")
    df_cust = pd.DataFrame(
        [
            {"Tipe": "Pelanggan Baru", "Jumlah": op["new_customers"]},
            {"Tipe": "Pelanggan Berulang", "Jumlah": op["returning_customers"]},
        ]
    )
    st.dataframe(df_cust, use_container_width=True, hide_index=True)

section_title("🗺️", "Sebaran Wilayah Terpadat")
top_areas = charts.get("top_areas", {})
pickup_df = pd.DataFrame(top_areas.get("pickup", []))
delivery_df = pd.DataFrame(top_areas.get("delivery", []))

map_rows = []
for role_name, frame in [("Jemput", pickup_df), ("Antar", delivery_df)]:
    if frame.empty:
        continue
    for _, r in frame.iterrows():
        key = next((k for k in AREA_COORDS if k in str(r["Area"]).lower()), None)
        if key:
            lat, lon = AREA_COORDS[key]
            map_rows.append(
                {
                    "Area": r["Area"],
                    "Peran": role_name,
                    "Jumlah": int(r["Jumlah"]),
                    "Persentase": float(r["Persentase"]),
                    "avg_cash": format_rupiah_compact(r["avg_cash"]),
                    "cancel_rate_pct": float(r["cancel_rate_pct"]),
                    "lat": lat,
                    "lon": lon,
                    "radius": max(450, int(r["Jumlah"]) * 85),
                }
            )

if map_rows:
    map_df = pd.DataFrame(map_rows)
    layer = pdk.Layer(
        "ScatterplotLayer",
        data=map_df,
        get_position="[lon, lat]",
        get_radius="radius",
        get_fill_color="[249, 115, 22, 48]",
        get_line_color="[251, 146, 60, 140]",
        line_width_min_pixels=1.2,
        pickable=True,
    )
    st.pydeck_chart(
        pdk.Deck(
            layers=[layer],
            initial_view_state=pdk.ViewState(
                latitude=map_df["lat"].mean(), longitude=map_df["lon"].mean(), zoom=12
            ),
            tooltip={
                "text": "{Area} ({Peran})\nPesanan: {Jumlah} ({Persentase}%)\nRata-rata: {avg_cash} | Batal: {cancel_rate_pct}%"
            },
        )
    )

t1, t2 = st.columns(2)
with t1:
    st.markdown("**Area Jemput Terpadat**")
    if not pickup_df.empty:
        st.dataframe(pickup_df[["Area", "Jumlah", "Persentase"]], use_container_width=True, hide_index=True)
with t2:
    st.markdown("**Area Antar Terpadat**")
    if not delivery_df.empty:
        st.dataframe(delivery_df[["Area", "Jumlah", "Persentase"]], use_container_width=True, hide_index=True)