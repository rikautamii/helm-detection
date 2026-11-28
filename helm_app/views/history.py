"""Riwayat Deteksi: summary stats, filter/search, paginated table, inspect dialog, CSV export."""
from __future__ import annotations

import math

import pandas as pd
import streamlit as st
from PIL import Image

from .. import detector, storage
from ..detector import HELMET, NO_HELMET, NONE
from ..ui import html, icon

PAGE_SIZE = 9
STATUS_LABEL = {HELMET: "Dengan Helm", NO_HELMET: "Tanpa Helm", NONE: "Tidak Terdeteksi"}
CONF_CLASS = {HELMET: "c-green", NO_HELMET: "c-red", NONE: "muted"}


def _csv(records: list[dict]) -> bytes:
    df = pd.DataFrame([{
        "id_deteksi": r["code"],
        "waktu_inferensi": r["time_label"],
        "status_helm": STATUS_LABEL[r["status"]],
        "confidence": round(r["confidence"] * 100, 1),
        "sumber": r["source"],
        "jumlah_berhelm": sum(d.kind == HELMET for d in r["detections"]),
        "jumlah_tanpa_helm": sum(d.kind == NO_HELMET for d in r["detections"]),
    } for r in records])
    return df.to_csv(index=False).encode("utf-8")


@st.dialog("Inspeksi Deteksi", width="large")
def _inspect(rec: dict) -> None:
    c1, c2 = st.columns([1.6, 1])
    with c1:
        if rec["image_path"].exists():
            img = Image.open(rec["image_path"]).convert("RGB")
            st.image(detector.annotate(img, rec["detections"]), width="stretch")
        else:
            st.warning("Berkas citra tidak ditemukan.")
    with c2:
        st.markdown(f"### {rec['code']}")
        html(f"""<span class="pill pill-{rec['status']}">{STATUS_LABEL[rec['status']]}</span>
        <div class="kv">
        <div><span>Confidence</span><span>{rec['confidence'] * 100:.1f}%</span></div>
        <div><span>Sumber</span><span>{rec['source']}</span></div>
        <div><span>Waktu</span><span>{rec['time_label']}</span></div>
        <div><span>Jumlah objek</span><span>{len(rec['detections'])}</span></div>
        </div>""")
        st.write("")
        for i, d in enumerate(rec["detections"], 1):
            st.caption(f"#{i} · {detector.LABELS[d.kind]} · {d.conf * 100:.1f}%")
        st.write("")
        if st.button("Hapus dari riwayat", icon=":material/delete:", width="stretch"):
            storage.delete(rec["id"])
            st.rerun()


def _stat(label: str, value: str, extra: str = "", cls: str = "", marker: str = "") -> str:
    return (f'<div class="stat"><div class="s-label"><span class="{cls}">{label}</span>{marker}</div>'
            f'<div class="s-value {cls}">{value}<small>{extra}</small></div></div>')


def render() -> None:
    records = storage.list_all()
    total = len(records)
    n_helm = sum(r["status"] == HELMET for r in records)
    n_no = sum(r["status"] == NO_HELMET for r in records)
    avg = sum(r["confidence"] for r in records) / total * 100 if total else 0.0
    pct = lambda n: f"{n / total * 100:.0f}%" if total else "0%"  # noqa: E731

    with st.container(key="card_histhead"):
        c1, c2 = st.columns([4, 1], vertical_alignment="center")
        with c1:
            html('<div class="hist-head"><div><h1>Riwayat Deteksi</h1>'
                 '<div class="muted">Daftar riwayat hasil deteksi.</div></div></div>')
        with c2, st.container(key="soft_csv"):
            st.download_button("Unduh CSV", _csv(records) if records else b"", "riwayat_deteksi.csv",
                               "text/csv", icon=":material/download:", disabled=not records, width="stretch")

    st.write("")
    cols = st.columns(4)
    cards = [
        _stat("TOTAL DETEKSI", str(total), marker=icon("grid", 16)),
        _stat("DENGAN HELM", str(n_helm), pct(n_helm), "c-green", '<span class="c-green">●</span>'),
        _stat("TANPA HELM", str(n_no), pct(n_no), "c-red", '<span class="c-red">●</span>'),
        _stat("RATA-RATA CONFIDENCE", f"{avg:.1f}%", cls="c-blue",
              marker=f'<span class="c-blue">{icon("target", 16)}</span>'),
    ]
    for col, card in zip(cols, cards):
        with col:
            html(card)

    st.write("")
    with st.container(key="card_table"):
        with st.container(key="table_toolbar"):
            t1, t2 = st.columns([2, 1], vertical_alignment="center")
            options = {"all": f"Semua ({total})", HELMET: f"Dengan Helm ({n_helm})", NO_HELMET: f"Tanpa Helm ({n_no})"}
            with t1:
                flt = st.segmented_control("Filter", list(options), format_func=options.get, default="all",
                                           key="hist_filter", label_visibility="collapsed") or "all"
            with t2:
                q = st.text_input("Cari", placeholder="Cari ID, sumber…", key="hist_q",
                                  label_visibility="collapsed", icon=":material/search:")

        rows = [r for r in records if flt == "all" or r["status"] == flt]
        if q:
            ql = q.strip().lower()
            rows = [r for r in rows if ql in r["code"].lower() or ql in r["source"].lower()
                    or ql in r["time_label"].lower()]

        pages = max(1, math.ceil(len(rows) / PAGE_SIZE))
        page = min(st.session_state.get("hist_page", 1), pages)
        view = rows[(page - 1) * PAGE_SIZE: page * PAGE_SIZE]

        widths = [1.3, 2.1, 1.3, 0.9, 0.9, 0.8]
        with st.container(key="table_rows"):
            head = st.columns(widths, vertical_alignment="center")
            for col, h in zip(head, ["ID Deteksi", "Waktu Inferensi", "Status Helm", "Confidence", "Sumber", ""]):
                col.markdown(f'<div class="th">{h}</div>', unsafe_allow_html=True)
            if not view:
                st.markdown('<div class="muted" style="padding:1.5rem 1rem;text-align:center">'
                            'Belum ada rekaman. Simpan hasil dari halaman Deteksi untuk mengisi riwayat.</div>',
                            unsafe_allow_html=True)
            for r in view:
                c = st.columns(widths, vertical_alignment="center")
                c[0].markdown(f'<div class="td-id">{r["code"]}</div>', unsafe_allow_html=True)
                c[1].markdown(f'<div class="td-time">{r["time_label"]}</div>', unsafe_allow_html=True)
                c[2].markdown(f'<span class="pill pill-{r["status"]}">{STATUS_LABEL[r["status"]]}</span>',
                              unsafe_allow_html=True)
                c[3].markdown(f'<b class="mono {CONF_CLASS[r["status"]]}" style="font-size:.85rem">'
                              f'{r["confidence"] * 100:.1f}%</b>', unsafe_allow_html=True)
                src_icon = icon("camera" if r["source"] == "Camera" else "file", 15)
                c[4].markdown(f'<div class="td-src">{src_icon}{r["source"]}</div>', unsafe_allow_html=True)
                if c[5].button("Inspeksi", key=f"insp_{r['id']}", width="stretch"):
                    _inspect(r)

        with st.container(key="table_footer"):
            f1, f2 = st.columns([2, 1.6], vertical_alignment="center")
            f1.caption(f"Menampilkan {len(view)} dari {len(rows)} rekaman inferensi")
            with f2, st.container(horizontal=True, horizontal_alignment="right", gap="small"):
                if st.button("Sebelumnya", disabled=page <= 1, key="pg_prev"):
                    st.session_state.hist_page = page - 1
                    st.rerun()
                first = max(1, min(page - 2, pages - 4))
                for p in range(first, min(pages, first + 4) + 1):
                    if st.button(str(p), key=f"pg_{p}", type="primary" if p == page else "secondary"):
                        st.session_state.hist_page = p
                        st.rerun()
                if st.button("Berikutnya", disabled=page >= pages, key="pg_next"):
                    st.session_state.hist_page = page + 1
                    st.rerun()
