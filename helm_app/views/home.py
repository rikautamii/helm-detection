"""Beranda: hero, feature cards, how-it-works steps and call-to-action."""
import streamlit as st
from PIL import Image

from .. import detector, storage
from ..ui import go, html, icon, img_data_uri

# Placeholder preview used before anything has been saved to history.
_PLACEHOLDER_SVG = """
<svg viewBox="0 0 640 340" xmlns="http://www.w3.org/2000/svg" style="display:block;width:100%;height:340px;background:#1B2236">
<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2A3350"/><stop offset="1" stop-color="#151B2C"/></linearGradient></defs>
<rect width="640" height="340" fill="url(#g)"/>
<path d="M0 260 L640 230 L640 340 L0 340Z" fill="#232B42"/>
<circle cx="300" cy="120" r="34" fill="#3A4566"/><rect x="262" y="155" width="76" height="110" rx="14" fill="#3A4566"/>
<circle cx="250" cy="275" r="34" fill="none" stroke="#4A5679" stroke-width="10"/><circle cx="400" cy="275" r="34" fill="none" stroke="#4A5679" stroke-width="10"/>
<path d="M250 275 L320 230 L400 275" stroke="#4A5679" stroke-width="10" fill="none"/>
<rect x="258" y="78" width="84" height="84" fill="none" stroke="#2FB37A" stroke-width="3"/>
<rect x="258" y="58" width="128" height="20" fill="#2FB37A"/>
<text x="264" y="72" font-family="Consolas,monospace" font-size="12" fill="#fff">HELMET: 96.8%</text>
<text x="16" y="24" font-family="Consolas,monospace" font-size="13" fill="#C9D3F0">Belum ada riwayat deteksi</text>
</svg>
"""


def _preview_block() -> None:
    records = storage.list_all()
    latest = next((r for r in records if r["image_path"].exists()), None)
    if latest:
        img = detector.annotate(Image.open(latest["image_path"]).convert("RGB"), latest["detections"])
        body = f'<img src="{img_data_uri(img)}" alt="Deteksi terbaru"/>'
        tag = f'<span class="live">{latest["code"]}</span>'
    else:
        body = _PLACEHOLDER_SVG
        tag = '<span class="live">Siap</span>'
    html(f"""
    <div class="preview">
      <div class="preview-head"><span style="display:flex;gap:.4rem;align-items:center">{icon("film", 14)} Pratinjau Deteksi</span>{tag}</div>
      {body}
    </div>""")


def render() -> None:
    with st.container(key="hero"):
        left, right = st.columns([1, 1.05], gap="large", vertical_alignment="center")
        with left:
            html("""
            <div class="hero-title">Deteksi Penggunaan Helm</div>
            <div class="hero-sub">Sistem deteksi otomatis kepatuhan helm berbasis computer vision.</div>
            """)
            b1, b2, _ = st.columns([1.15, 1.25, 1], gap="small")
            b1.button("Mulai Deteksi", type="primary", icon=":material/play_arrow:",
                      on_click=go, args=("detect",), width="stretch")
            with b2:
                html(f'<a class="link-btn" href="#cara-kerja" target="_self">{icon("grid", 15)} Lihat Cara Kerja</a>')
        with right:
            _preview_block()

    st.write("")
    html('<div class="eyebrow">Fitur Utama</div><div class="section-title">Tentang Sistem</div>')
    features = [
        ("upload", "Upload Gambar", "Unggah berkas citra JPG/PNG untuk pengujian."),
        ("camera", "Kamera Perangkat", "Gunakan kamera langsung untuk pengujian real-time."),
        ("scan", "Analisis Computer Vision",
         "YOLOv8 menandai setiap kepala pengendara beserta tingkat keyakinan model."),
    ]
    for col, (ic, title, desc) in zip(st.columns(3), features):
        with col:
            html(f'<div class="card feature"><div class="icon-tile">{icon(ic)}</div><h4>{title}</h4><p>{desc}</p></div>')

    st.write("")
    html('<div id="cara-kerja"></div><div class="eyebrow">Alur Kerja</div><div class="section-title">Cara Kerja Sistem</div>')
    steps = [
        ("camera_plus", "Unggah Data", "Sistem menerima citra pengendara dari unggahan berkas atau kamera perangkat."),
        ("cpu", "Analisis Pola",
         "Model YOLO yang sudah dilatih mencari kepala pengendara dan mengklasifikasikan: berhelm atau tidak."),
        ("report", "Laporan Hasil", "Status kepatuhan, skor confidence, dan anotasi bounding box ditampilkan serta bisa disimpan."),
    ]
    for i, (col, (ic, title, desc)) in enumerate(zip(st.columns(3), steps), start=1):
        with col:
            html(f"""<div class="card step"><div class="step-num">{i}</div>
            <div class="step-icon">{icon(ic, 26, 1.8)}</div><h3>{title}</h3><p>{desc}</p></div>""")

    st.write("")
    with st.container(key="cta"):
        c1, c2 = st.columns([4, 1], vertical_alignment="center")
        with c1:
            html(f'<div class="cta-label"><span class="icon-tile">{icon("play", 18)}</span>Siap Menguji Model?</div>')
        c2.button("Mulai Sekarang", type="primary", icon=":material/arrow_forward:",
                  on_click=go, args=("detect",), width="stretch")
