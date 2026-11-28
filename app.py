"""Helmet Detection AI — Streamlit interface.

Run with:  streamlit run app.py
"""
import streamlit as st

from helm_app.styles import CSS
from helm_app.ui import footer, go, html, icon
from helm_app.views import detect, history, home

st.set_page_config(page_title="Helmet Detection AI", page_icon="🪖", layout="wide",
                   initial_sidebar_state="collapsed")
st.markdown(CSS, unsafe_allow_html=True)

PAGES = {"home": ("Beranda", home), "detect": ("Deteksi", detect), "history": ("Riwayat Deteksi", history)}
st.session_state.setdefault("page", "home")

with st.container(key="topnav", horizontal=True, vertical_alignment="center", gap="small"):
    st.markdown('<div class="brand">Helmet<br/>Detection AI</div>', unsafe_allow_html=True, width="content")
    for key, (label, _) in PAGES.items():
        st.button(label, key=f"nav_{key}", type="primary" if st.session_state.page == key else "tertiary",
                  on_click=go, args=(key,))
    with st.container(key="navavatar", width="content"):
        html(f'<div class="avatar">{icon("user", 17)}</div>')

PAGES[st.session_state.page][1].render()
footer()
