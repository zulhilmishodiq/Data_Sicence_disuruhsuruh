"""
Halaman Beranda & Manajemen Dataset.
"""

import shutil
from datetime import datetime
from pathlib import Path
import streamlit as st
from views.ui_helpers import BASE_DIR, render_brand_header
from services.preprocessing import load_and_merge_datasets, read_raw_file, validate_and_preprocess

ACTIVE_DIR = BASE_DIR / "data" / "active"
ARCHIVE_DIR = BASE_DIR / "data" / "archive"
SUPPORTED_EXTS = {".xlsx", ".xls", ".csv"}

ACTIVE_DIR.mkdir(parents=True, exist_ok=True)
ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)


def active_files() -> list[Path]:
    return sorted(
        [p for p in ACTIVE_DIR.iterdir() if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS]
    )


render_brand_header(
    "DisuruhSuruh Business Analytics",
    "Pusat pengelolaan data transaksi, ringkasan kinerja, dan analisis interaktif.",
    width=250,
)

st.warning(
    "Penyimpanan lokal (`data/active/` & `data/archive/`) pada Streamlit Community Cloud bersifat *ephemeral*; "
    "file hasil unggah dapat hilang saat *container* restart."
)

files = active_files()
with st.container(border=True):
    st.subheader("📁 Dataset Aktif")
    if not files:
        st.info("Belum ada file di `data/active/`.")
    else:
        df_all = load_and_merge_datasets(files)
        periods = sorted(df_all["source_file"].dropna().unique().tolist())
        k1, k2 = st.columns(2)
        k1.metric("File Aktif", len(files))
        k2.metric("Baris Valid", f"{len(df_all):,}")
        st.markdown(
            "".join(f'<span class="period-badge">{p}</span>' for p in periods),
            unsafe_allow_html=True,
        )
        with st.expander("Daftar file aktif"):
            for f in files:
                st.write(f"- `{f.name}`")

st.markdown('<div class="block-spacer"></div>', unsafe_allow_html=True)

with st.container(border=True):
    st.subheader("⬆️ Unggah Dataset Baru")
    up = st.file_uploader("Pilih berkas (.xlsx, .xls, .csv)", type=["xlsx", "xls", "csv"])
    mode = st.radio(
        "Mode Penyimpanan",
        ["Tambahkan ke dataset aktif", "Ganti seluruh dataset aktif (arsipkan lama)"],
        horizontal=True,
    )
    if up is not None and st.button("Validasi & Simpan", type="primary"):
        tmp_path = BASE_DIR / "data" / f"_tmp_{up.name}"
        try:
            with tmp_path.open("wb") as out:
                out.write(up.getbuffer())
            raw_df = read_raw_file(tmp_path)
            clean_df = validate_and_preprocess(raw_df, source_filename=up.name)
            if mode.startswith("Ganti"):
                ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                for old in active_files():
                    shutil.move(str(old), str(ARCHIVE_DIR / f"{ts}_{old.name}"))
            shutil.move(str(tmp_path), str(ACTIVE_DIR / up.name))
            st.success(f"Tersimpan: **{up.name}** ({len(clean_df):,} baris).")
            st.rerun()
        except Exception as exc:
            if tmp_path.exists():
                tmp_path.unlink()
            st.error(f"Gagal memproses file: {exc}")