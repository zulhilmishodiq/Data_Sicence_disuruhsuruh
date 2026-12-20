"""
Generator insight bisnis untuk DisuruhSuruh.
"""

from __future__ import annotations

import re
import pandas as pd

MONTH_NAMES_ID = {
    1: "Januari",
    2: "Februari",
    3: "Maret",
    4: "April",
    5: "Mei",
    6: "Juni",
    7: "Juli",
    8: "Agustus",
    9: "September",
    10: "Oktober",
    11: "November",
    12: "Desember",
}


def format_rupiah_compact(value: float) -> str:
    amount = float(value or 0.0)
    sign = "-" if amount < 0 else ""
    abs_val = abs(amount)
    if abs_val >= 1_000_000_000:
        return f"{sign}Rp {abs_val / 1_000_000_000:.2f} M"
    if abs_val >= 1_000_000:
        return f"{sign}Rp {abs_val / 1_000_000:.2f} jt"
    if abs_val >= 1_000:
        return f"{sign}Rp {abs_val / 1_000:.0f} rb"
    return f"{sign}Rp {abs_val:,.0f}"


def _format_period_id(period_key: object) -> str:
    text = str(period_key or "").strip()
    match = re.match(r"^(\d{4})[-/](\d{1,2})$", text)
    if match:
        year = int(match.group(1))
        month = int(match.group(2))
        month_name = MONTH_NAMES_ID.get(month)
        if month_name:
            return f"{month_name} {year}"
    return text


def _is_missing_label(series: pd.Series) -> pd.Series:
    cleaned = series.fillna("").astype(str).str.strip().str.lower()
    return cleaned.isin({"", "-", "none", "nan", "tidak terdeteksi", "tidak diketahui", "unknown"})


def _detect_multi_staff_orders(df: pd.DataFrame, order_col: str) -> int:
    if df.empty or order_col not in df.columns or "staff_name" not in df.columns:
        return 0
    valid = df[~_is_missing_label(df["staff_name"])].copy()
    if valid.empty:
        return 0
    staff_counts = valid.groupby(order_col)["staff_name"].nunique()
    return int((staff_counts > 1).sum())


def generate_business_insights(
    df: pd.DataFrame,
    is_filtered: bool = False,
    staff_filter: str | None = None,
    month_filter: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
) -> list[str]:
    if df is None or df.empty:
        return [
            "<strong>Catatan data:</strong> Tidak ada baris transaksi pada filter aktif -> "
            "metrik keuangan dan penugasan tidak dapat dievaluasi -> "
            "perluas rentang tanggal atau reset filter bulan, layanan, dan mitra."
        ]

    has_cancel_col = "is_cancel" in df.columns
    completed = df[~df["is_cancel"]].copy() if has_cancel_col else df.copy()
    canceled = df[df["is_cancel"]].copy() if has_cancel_col else df.iloc[0:0].copy()

    order_col = "unique_order_key" if "unique_order_key" in df.columns else "order_id"
    insights: list[str] = []

    if not completed.empty and "service_type" in completed.columns and "cash" in completed.columns:
        svc_clean = completed[~_is_missing_label(completed["service_type"])].copy()
        if not svc_clean.empty:
            grp = svc_clean.groupby("service_type", dropna=True).agg(
                orders=(order_col, "nunique"),
                cash=("cash", "sum"),
            )
            top_vol_svc = str(grp["orders"].idxmax())
            top_vol_cnt = int(grp.loc[top_vol_svc, "orders"])
            top_cash_svc = str(grp["cash"].idxmax())
            top_cash_val = float(grp.loc[top_cash_svc, "cash"])
            total_comp = max(int(completed[order_col].nunique()), 1)
            vol_pct = (top_vol_cnt / total_comp) * 100

            if top_vol_svc == top_cash_svc:
                implication = "ketergantungan pendapatan tinggi pada satu lini layanan"
                action = "jaga ketersediaan armada dan SLA layanan utama sambil menguji paket bundling layanan lain."
            else:
                implication = (
                    f"volume besar di {top_vol_svc} belum sebanding dengan nilai kas per pesanan "
                    f"dibanding {top_cash_svc}"
                )
                action = (
                    f"tinjau tarif minimum dan biaya tambahan {top_vol_svc}, serta pertahankan standar "
                    f"kualitas {top_cash_svc}."
                )

            insights.append(
                f"<strong>{top_vol_svc}</strong> memimpin volume ({top_vol_cnt:,} pesanan, {vol_pct:.1f}%), "
                f"sedangkan kas tertinggi berasal dari <strong>{top_cash_svc}</strong> "
                f"({format_rupiah_compact(top_cash_val)}) -> {implication} -> {action}"
            )

    subsidy_flagged = False
    if {"service_type", "cash", "car_cost"}.issubset(completed.columns) and not completed.empty:
        svc_fin = completed[~_is_missing_label(completed["service_type"])].groupby("service_type").agg(
            cash=("cash", "sum"),
            car_cost=("car_cost", "sum"),
        )
        subsidy_rows = svc_fin[svc_fin["car_cost"] > svc_fin["cash"]]
        if not subsidy_rows.empty:
            subsidy_flagged = True
            svc_name = str(subsidy_rows.index[0])
            c_val = float(subsidy_rows.loc[svc_name, "cash"])
            m_val = float(subsidy_rows.loc[svc_name, "car_cost"])
            insights.append(
                f"Anomali/subsidi terdeteksi pada <strong>{svc_name}</strong>: biaya mobil "
                f"({format_rupiah_compact(m_val)}) melebihi pemasukan ({format_rupiah_compact(c_val)}) "
                f"-> potensi gerusan margin operasional terpisah (bukan kesalahan potongan upah mitra) -> "
                f"audit rute, alokasi armada, dan skema penagihan biaya mobil pada layanan tersebut."
            )

    if not is_filtered and not subsidy_flagged and not completed.empty and {"period_key", "cash"}.issubset(completed.columns):
        monthly = completed.groupby("period_key", dropna=True)["cash"].sum().sort_index()
        if len(monthly) >= 2:
            prev_k, curr_k = monthly.index[-2], monthly.index[-1]
            prev_v, curr_v = float(monthly.iloc[-2]), float(monthly.iloc[-1])
            pct = ((curr_v - prev_v) / prev_v * 100) if prev_v else 0.0
            prev_label = _format_period_id(prev_k)
            curr_label = _format_period_id(curr_k)
            if pct >= 0:
                impl = "kapasitas mitra dan armada berisiko tertekan jika lonjakan berlanjut"
                act = "siapkan jadwal cadangan mitra dan cek kapasitas kendaraan sebelum periode berikutnya."
            else:
                impl = "tekanan pada arus kas masuk dan utilisasi tim operasional"
                act = "audit retensi pelanggan berulang serta kelengkapan pencatatan transaksi per layanan."
            insights.append(
                f"Pemasukan berubah <strong>{pct:+.1f}%</strong> dari {prev_label} "
                f"({format_rupiah_compact(prev_v)}) ke {curr_label} ({format_rupiah_compact(curr_v)}) -> "
                f"{impl} -> {act}"
            )

    if not completed.empty and {"cash", "freelancer_payment", "admin_fee"}.issubset(completed.columns):
        total_cash = float(completed["cash"].sum())
        total_freelance = float(completed["freelancer_payment"].sum())
        total_admin = float(completed["admin_fee"].sum())
        if total_cash > 0:
            admin_pct = (total_admin / total_cash) * 100
            insights.append(
                f"Porsi potongan admin sebesar <strong>{admin_pct:.1f}%</strong> "
                f"({format_rupiah_compact(total_admin)}) dari pemasukan {format_rupiah_compact(total_cash)}, "
                f"dengan bayaran mitra {format_rupiah_compact(total_freelance)} -> "
                f"margin platform dan beban terpisah perlu dipantau terpisah dari upah mitra -> "
                f"verifikasi konsistensi tarif admin serta rekonsiliasi biaya mobil di luar komponen upah."
            )

    if not completed.empty and "staff_name" in completed.columns:
        staff_series = completed["staff_name"].dropna().astype(str).str.strip()
        staff_series = staff_series[~_is_missing_label(staff_series)]
        if not staff_series.empty:
            vc = staff_series.value_counts()
            top_staff = str(vc.index[0])
            top_assign = int(vc.iloc[0])
            total_assign = max(int(len(staff_series)), 1)
            share_pct = (top_assign / total_assign) * 100
            periode_note = ""
            if month_filter:
                periode_note = f" pada {_format_period_id(month_filter)}"
            elif start_date or end_date:
                periode_note = f" pada rentang {start_date or '...'} s.d. {end_date or '...'}"

            if staff_filter:
                comp_orders = int(completed[order_col].nunique()) if order_col in completed.columns else len(completed)
                insights.append(
                    f"Mitra <strong>{staff_filter}</strong> mencatat <strong>{len(completed):,} penugasan selesai</strong> "
                    f"({comp_orders:,} pesanan){periode_note} -> "
                    f"konsentrasi kinerja pada satu mitra menyulitkan rotasi bila berhalangan -> "
                    f"distribusikan antrean cadangan ke mitra aktif lain untuk menjaga SLA."
                )
            else:
                insights.append(
                    f"<strong>{top_staff}</strong> mencatat <strong>{top_assign:,} penugasan selesai</strong> "
                    f"({share_pct:.1f}% dari total penugasan){periode_note} -> "
                    f"risiko kelelahan dan antrean menumpuk pada satu mitra -> "
                    f"seimbangkan pembagian tugas ke mitra dengan utilisasi lebih rendah."
                )

    cancel_count = (
        int(canceled[order_col].dropna().nunique())
        if (not canceled.empty and order_col in canceled.columns)
        else int(len(canceled))
    )
    completed_count = (
        int(completed[order_col].dropna().nunique())
        if (not completed.empty and order_col in completed.columns)
        else int(len(completed))
    )
    denom = max(completed_count + cancel_count, 1)
    cancel_rate = (cancel_count / denom) * 100

    if cancel_count > 0:
        risk_note = (
            "perlu perhatian khusus pada alur konfirmasi pesanan"
            if cancel_rate >= 5.0
            else "masih dalam batas pantauan operasional"
        )
        insights.append(
            f"Tercatat <strong>{cancel_count} pesanan</strong> dibatalkan dengan rasio pembatalan "
            f"<strong>{cancel_rate:.2f}%</strong> -> {risk_note} -> "
            f"lengkapi pencatatan status/kode pembatalan di sumber data sebelum menarik kesimpulan penyebab."
        )
    elif is_filtered:
        insights.append(
            "Rasio pembatalan <strong>0.00%</strong> pada filter aktif -> "
            "tidak ada kebocoran pesanan batal pada irisan data ini -> "
            "pertahankan alur verifikasi pesanan dan konfirmasi mitra."
        )

    if not completed.empty and {"pickup_area", "delivery_area"}.issubset(completed.columns):
        p_clean = completed[~_is_missing_label(completed["pickup_area"])]
        d_clean = completed[~_is_missing_label(completed["delivery_area"])]
        if not p_clean.empty and not d_clean.empty:
            p_vc = p_clean["pickup_area"].astype(str).str.strip().value_counts()
            d_vc = d_clean["delivery_area"].astype(str).str.strip().value_counts()
            insights.append(
                f"Konsentrasi tertinggi berada di area pengambilan <strong>{p_vc.index[0]}</strong> "
                f"({int(p_vc.iloc[0]):,} pesanan) dan pengantaran <strong>{d_vc.index[0]}</strong> "
                f"({int(d_vc.iloc[0]):,} pesanan) -> "
                f"ketimpangan koridor dapat memperpanjang waktu tempuh kosong -> "
                f"tempatkan mitra siaga di koridor utama tersebut."
            )

    insights = insights[:5]

    notes: list[str] = []
    for col, label in [
        ("staff_name", "nama mitra"),
        ("pickup_area", "area pengambilan"),
        ("delivery_area", "area pengantaran"),
        ("service_type", "jenis layanan"),
    ]:
        if col in df.columns:
            raw = df[col].fillna("").astype(str).str.strip()
            if (raw == "-").any() or raw.eq("").any():
                notes.append(f"nilai kosong/tanda '-' pada {label}")

    multi_staff_orders = _detect_multi_staff_orders(df, order_col)
    if multi_staff_orders > 0:
        notes.append(f"{multi_staff_orders:,} pesanan multi-petugas")

    if notes:
        note_text = ", ".join(notes[:3])
        insights.append(
            f"<strong>Catatan kualitas data:</strong> Terdeteksi {note_text} pada filter aktif -> "
            f"penjumlahan baris dapat menghitung ulang pesanan yang sama -> "
            f"validasi kolom kunci pesanan dan kelengkapan isian sebelum pelaporan final."
        )
    else:
        insights.append(
            "<strong>Catatan kualitas data:</strong> Tidak terdeteksi tanda '-' atau pesanan multi-petugas "
            "pada filter aktif -> metrik siap dipakai untuk evaluasi awal -> "
            "tetap periksa kelengkapan kolom opsional saat impor data baru."
        )

    return insights[:6]