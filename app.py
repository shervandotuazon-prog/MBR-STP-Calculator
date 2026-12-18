import streamlit as st

st.set_page_config(page_title="ATI STP Process & Civil Calculator", layout="wide")

pg = st.navigation([
    st.Page("pages/1_MBR.py", title="MBR"),
    st.Page("pages/2_MBBR_MBR_Hybrid.py", title="MBBR MBR Hybrid"),
])
pg.run()
