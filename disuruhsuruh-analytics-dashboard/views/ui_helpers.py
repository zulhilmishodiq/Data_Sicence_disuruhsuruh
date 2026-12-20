"""Helper UI bersama untuk aplikasi Streamlit DisuruhSuruh."""

import base64
from pathlib import Path
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent

LOGO_CANDIDATES = [
    BASE_DIR / "assets" / "Logo_disuruhsuruh.png",
    BASE_DIR / "assets" / "Logo_disuruhsuruh.jpg",
]
LOGO_PATH = next((p for p in LOGO_CANDIDATES if p.exists()), LOGO_CANDIDATES[0])
HAS_LOGO = LOGO_PATH.exists()

SERVICE_COLOR_DOMAIN = [
    "Jasa Antar",
    "Jasa Bersih-Bersih",
    "Jasa Angkutan",
    "Jasa Lainnya",
]
SERVICE_COLOR_RANGE = ["#f97316", "#38bdf8", "#22c55e", "#a855f7"]

BRAND_HEADER_LOGO_SIZE = 96


def _logo_data_uri() -> str | None:
    if not HAS_LOGO:
        return None
    ext = LOGO_PATH.suffix.lower().lstrip(".")
    mime = "image/jpeg" if ext in {"jpg", "jpeg"} else "image/png"
    b64 = base64.b64encode(LOGO_PATH.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def format_jt_label(value: float) -> str:
    """Format singkat nilai Rupiah (mis. 35jt, 6.5jt, 500rb)."""
    val = float(value or 0.0)
    sign = "-" if val < 0 else ""
    abs_val = abs(val)
    if abs_val >= 1_000_000_000:
        num = abs_val / 1_000_000_000
        return f"{sign}{num:.0f}M" if num.is_integer() else f"{sign}{num:.1f}M"
    if abs_val >= 1_000_000:
        num = abs_val / 1_000_000
        return f"{sign}{num:.0f}jt" if num.is_integer() else f"{sign}{num:.1f}jt"
    if abs_val >= 1_000:
        return f"{sign}{abs_val / 1_000:.0f}rb"
    return f"{sign}{abs_val:.0f}"


def inject_global_styles() -> None:
    st.markdown(
        f"""
        <style>
            .block-spacer {{ height: 1.15rem; }}
            .section-header {{
                display: flex;
                align-items: center;
                gap: 0.55rem;
                font-size: 1.24rem;
                font-weight: 700;
                margin-top: 1.25rem;
                margin-bottom: 0.85rem;
                color: #f9fafb;
            }}
            .kpi-card {{
                background: #161b22;
                border: 1px solid #2b323d;
                border-radius: 10px;
                padding: 13px 15px;
                margin-bottom: 10px;
                min-height: 104px;
            }}
            .kpi-label {{ font-size: 0.8rem; color: #9ca3af; margin-bottom: 5px; }}
            .kpi-value {{ font-size: 1.38rem; font-weight: 700; color: #f9fafb; line-height: 1.2; }}
            .kpi-sub {{ font-size: 0.78rem; color: #fb923c; margin-top: 5px; }}
            .insight-card {{
                background: #161b22;
                border-left: 4px solid #f97316;
                border-top: 1px solid #2a313c;
                border-right: 1px solid #2a313c;
                border-bottom: 1px solid #2a313c;
                border-radius: 8px;
                padding: 11px 15px;
                margin-bottom: 10px;
                font-size: 0.93rem;
                line-height: 1.5;
                overflow-wrap: anywhere;
            }}
            .period-badge {{
                display: inline-block;
                background: rgba(249, 115, 22, 0.16);
                color: #fb923c;
                border: 1px solid rgba(249, 115, 22, 0.45);
                padding: 3px 10px;
                border-radius: 999px;
                font-size: 0.82rem;
                margin: 2px 6px 2px 0;
            }}
            .legend-strip {{
                display: flex;
                flex-wrap: wrap;
                justify-content: center;
                gap: 16px;
                margin-top: 8px;
                padding: 7px 12px;
                background: #11161d;
                border: 1px solid #262e38;
                border-radius: 8px;
                font-size: 0.84rem;
                color: #e5e7eb;
            }}
            .legend-item {{ display: inline-flex; align-items: center; gap: 7px; }}
            .legend-dot {{ width: 11px; height: 11px; border-radius: 3px; display: inline-block; }}

            /* Header halaman: seragam lintas Beranda, Dashboard, dan Interactive */
            .brand-header-wrap {{
                display: flex;
                align-items: center;
                gap: 18px;
                margin-bottom: 0.85rem;
            }}
            .brand-header-logo {{
                width: {BRAND_HEADER_LOGO_SIZE}px !important;
                height: {BRAND_HEADER_LOGO_SIZE}px !important;
                min-width: {BRAND_HEADER_LOGO_SIZE}px !important;
                flex-shrink: 0;
                display: flex;
                align-items: center;
                justify-content: center;
            }}
            .brand-header-logo img {{
                width: {BRAND_HEADER_LOGO_SIZE}px !important;
                height: {BRAND_HEADER_LOGO_SIZE}px !important;
                max-width: {BRAND_HEADER_LOGO_SIZE}px !important;
                max-height: {BRAND_HEADER_LOGO_SIZE}px !important;
                object-fit: contain !important;
                border: none !important;
                background: transparent !important;
                border-radius: 0 !important;
            }}
            .brand-header-title {{
                margin: 0;
                font-size: 2.25rem;
                font-weight: 800;
                line-height: 1.15;
                color: #f9fafb;
            }}
            .brand-header-sub {{
                margin: 6px 0 0 0;
                font-size: 0.98rem;
                color: #9ca3af;
            }}

            /* Sidebar top logo (st.logo): polos, lebih besar, konsisten */
            [data-testid="stSidebarHeader"] {{
                min-height: 92px !important;
                padding: 12px 16px 8px 16px !important;
                align-items: center !important;
            }}
            [data-testid="stSidebarHeader"] a,
            [data-testid="stSidebarHeader"] [data-testid="stLogo"] {{
                height: 72px !important;
                max-height: 72px !important;
                width: auto !important;
                max-width: 100% !important;
            }}
            [data-testid="stSidebarHeader"] img {{
                height: 72px !important;
                min-height: 72px !important;
                max-height: 72px !important;
                width: auto !important;
                max-width: 200px !important;
                object-fit: contain !important;
                border: none !important;
                background: transparent !important;
                border-radius: 0 !important;
            }}
            .sidebar-bottom-spacer {{ height: 0.25rem; }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_brand_header(title: str, subtitle: str | None = None, width: int | None = None) -> None:
    size = BRAND_HEADER_LOGO_SIZE if width is None else int(width)
    uri = _logo_data_uri()
    logo_html = (
        f'<div class="brand-header-logo" style="width:{size}px;height:{size}px;min-width:{size}px;">'
        f'<img src="{uri}" alt="Logo DisuruhSuruh" style="width:{size}px;height:{size}px;max-width:{size}px;max-height:{size}px;" />'
        f"</div>"
        if uri
        else ""
    )
    sub_html = f'<p class="brand-header-sub">{subtitle}</p>' if subtitle else ""
    st.markdown(
        f'<div class="brand-header-wrap">{logo_html}'
        f'<div><h1 class="brand-header-title">{title}</h1>{sub_html}</div>'
        f"</div>",
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value: str, sub: str = "") -> None:
    sub_html = f'<div class="kpi-sub">{sub}</div>' if sub else ""
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>{sub_html}</div>',
        unsafe_allow_html=True,
    )