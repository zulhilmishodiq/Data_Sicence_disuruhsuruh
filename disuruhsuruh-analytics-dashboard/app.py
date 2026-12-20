"""
Entry point DisuruhSuruh Analytics Dashboard.
"""

import streamlit as st
from views.ui_helpers import (
    HAS_LOGO,
    LOGO_PATH,
    inject_global_styles,
)

st.set_page_config(
    page_title="DisuruhSuruh Analytics",
    page_icon=str(LOGO_PATH) if HAS_LOGO else "📊",
    layout="wide",
)

inject_global_styles()

if HAS_LOGO:
    st.logo(str(LOGO_PATH), icon_image=str(LOGO_PATH), size="large")

pg = st.navigation(
    [
        st.Page("views/beranda.py", title="Beranda & Dataset", icon="📂", default=True),
        st.Page("views/dashboard_analisis.py", title="Dashboard Analisis", icon="📈"),
        st.Page("views/interactive_analisis.py", title="Interactive Analisis", icon="🔍"),
    ]
)

with st.sidebar:
    st.markdown('<div class="sidebar-bottom-spacer"></div>', unsafe_allow_html=True)

pg.run()