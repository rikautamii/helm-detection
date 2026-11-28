"""Deteksi: input (upload / camera / samples), annotated result and verdict panel."""
from __future__ import annotations

import hashlib

import av
import streamlit as st
from PIL import Image
from streamlit_webrtc import WebRtcMode, webrtc_streamer

from .. import detector, storage
from ..detector import HELMET, NO_HELMET, NONE
from ..live import LiveDetector
from ..ui import get_model, html, icon, sample_path

VERDICT = {
    HELMET: dict(title="HELM TERDETEKSI", sub="Memenuhi standar regulasi keselamatan pengendara",
                 tag="VALID", status="Terdeteksi (Sesuai Regulasi)", ic="shield_check", color="var(--green)"),
    NO_HELMET: dict(title="TANPA HELM", sub="Pengendara terdeteksi tidak menggunakan helm",
                    tag="PELANGGARAN", status="Pelanggaran Regulasi", ic="alert", color="var(--red)"),
    NONE: dict(title="TIDAK ADA OBJEK", sub="Tidak ada kepala pengendara di atas ambang confidence",
               tag="N/A", status="Tidak Terdeteksi", ic="help", color="#8A91A6"),
}


def _reset_result() -> None:
    for k in ("det_result", "det_time", "det_saved"):
        st.session_state.pop(k, None)


def _set_input(image: Image.Image, source: str, key: str) -> None:
    """Swap in a new input image; any previous result is cleared."""
    if st.session_state.get("det_key") != key:
        st.session_state.det_key = key
        st.session_state.det_image = detector.prepare(image)
        st.session_state.det_source = source
        _reset_result()


def _run_pipeline() -> None:
    image = st.session_state.get("det_image")
    if image is None:
        st.session_state.det_flash = "Pilih gambar atau ambil foto terlebih dahulu."
        return
    with st.spinner("Menjalankan pipeline deteksi…"):
        size = st.session_state.imgsz
        result = detector.run(get_model(), image, conf=st.session_state.conf,
                              imgsz=None if size == "Otomatis" else size)
    st.session_state.det_result = result
    st.session_state.det_time = storage.now()
    st.session_state.det_saved = None


def _load_sample(kind: str) -> None:
    path = sample_path(kind)
    if path is None:
        return
    st.session_state.mode = "Upload Gambar"
    _set_input(Image.open(path), "Sampel", f"sample:{kind}")
    _run_pipeline()


def _save() -> None:
    rec = storage.save(st.session_state.det_image, st.session_state.det_result,
                       st.session_state.det_source, st.session_state.det_time)
    st.session_state.det_saved = rec["code"]


def _mode_bar() -> None:
    with st.container(key="card_modebar"):
        with st.container(key="modebar"):
            c1, c2, c3, c4 = st.columns([2.6, 1.2, 0.9, 0.9], vertical_alignment="center")
            with c1:
                st.segmented_control("Mode input", ["Upload Gambar", "Kamera Perangkat"], key="mode",
                                     label_visibility="collapsed", on_change=lambda: None)
            c2.markdown('<div class="sample-label">SAMPEL:</div>', unsafe_allow_html=True)
            for col, kind, label, key in ((c3, HELMET, "Dengan Helm", "sample_helmet"),
                                          (c4, NO_HELMET, "Tanpa Helm", "sample_nohelmet")):
                missing = sample_path(kind) is None
                col.button(label, key=key, on_click=_load_sample, args=(kind,), disabled=missing,
                           width="stretch",
                           help=f"Tambahkan samples/{'dengan_helm' if kind == HELMET else 'tanpa_helm'}.jpg"
                           if missing else None)


def _input_area() -> None:
    with st.container(key="card_input"):
        up = st.file_uploader("Seret gambar atau klik Browse files — JPG, PNG (Maks. 10MB)",
                              type=["jpg", "jpeg", "png"], key="uploader")
        if up is not None:
            _set_input(Image.open(up), "Upload", "upload:" + hashlib.md5(up.getvalue()).hexdigest())

        _, b1, b2, _ = st.columns([1.4, 1, 1, 1.4])
        b1.button("Jalankan Pipeline", type="primary", icon=":material/play_arrow:",
                  on_click=_run_pipeline, width="stretch")
        with b2.popover("Pengaturan Model", icon=":material/tune:", width="stretch"):
            st.slider("Ambang confidence", 0.05, 0.95, key="conf", step=0.05,
                      help="Kotak di bawah ambang ini diabaikan. Notebook memakai 0.40.")
            st.select_slider("Ukuran input (imgsz)", ["Otomatis", 320, 480, 640, 960, 1280], key="imgsz",
                             help="Otomatis = ukuran asli gambar (maks. 960). Foto kecil/close-up jadi lebih akurat; memaksa 960 pada foto kecil bisa menurunkan confidence.")

    flash = st.session_state.pop("det_flash", None)
    if flash:
        st.warning(flash, icon=":material/info:")


def _viz_panel(result) -> None:
    with st.container(key="card_viz"):
        h1, h2 = st.columns([1.6, 1], vertical_alignment="center")
        with h1:
            html(f'<div class="panel-title">{icon("layers")} Visualisasi Anotasi Citra</div>')
        with h2:
            opts = st.pills("Tampilan", ["Bounding Box", "Skor"], selection_mode="multi",
                            default=["Bounding Box", "Skor"], key="viz_opts", label_visibility="collapsed")
        image = st.session_state.get("det_image")
        if image is None:
            html(f'<div class="empty-viz">{icon("image", 36, 1.5)}<div>Belum ada citra.<br/>'
                 'Unggah gambar atau ambil foto untuk memulai.</div></div>')
        elif result is None:
            st.image(image, width="stretch",
                     caption="Pratinjau input — klik Jalankan Pipeline untuk mendeteksi.")
        else:
            shown = detector.annotate(image, result.detections, "Bounding Box" in opts, "Skor" in opts)
            st.image(shown, width="stretch")

    with st.container(key="card_cases"):
        c1, c2, c3 = st.columns([2.2, 1, 1], vertical_alignment="center")
        with c1:
            html('<div class="panel-title">⇄ Simulasi Kasus Uji</div>'
                 '<div class="muted" style="font-size:.8rem">Beralih antara citra berhelm vs pelanggaran tanpa helm</div>')
        for col, kind, label, key in ((c2, HELMET, "Kasus A: Dengan Helm", "case_a"),
                                      (c3, NO_HELMET, "Kasus B: Tanpa Helm", "case_b")):
            missing = sample_path(kind) is None
            col.button(label, key=key, on_click=_load_sample, args=(kind,), disabled=missing,
                       width="stretch",
                       help="Letakkan gambar contoh di folder samples/ (lihat README)" if missing else None)


def _verdict_html(result, source: str, when: str, extra_rows: str = "") -> str:
    v = VERDICT[result.status]
    top = result.top
    pct = result.confidence * 100
    # the score bar takes the colour/label of the most confident box, not of the verdict
    top_color = VERDICT[top.kind]["color"] if top else VERDICT[NONE]["color"]
    top_label = (f'<span class="conf-tag" style="color:{top_color}">'
                 f'{"Pakai Helm" if top.kind == HELMET else "Tanpa Helm"}</span>') if top else ""
    n_helm, n_no = result.count(HELMET), result.count(NO_HELMET)
    return f"""<div class="verdict v-{result.status}"><div class="badge-icon">{icon(v["ic"])}</div>
    <div><div class="v-title">{v["title"]}</div><div class="v-sub">{v["sub"]}</div></div>
    <span class="v-tag">{v["tag"]}</span></div>
    <div class="count-grid">
    <div class="count-tile ct-helmet"><span>Pakai Helm</span><b>{n_helm}</b><small>orang</small></div>
    <div class="count-tile ct-no_helmet"><span>Tanpa Helm</span><b>{n_no}</b><small>orang</small></div>
    </div>
    <div class="conf-row"><span>Confidence Score Tertinggi {top_label}</span>
    <b style="color:{top_color}">{pct:.1f}%</b></div>
    <div class="bar"><div style="width:{pct:.1f}%;background:{top_color}"></div></div>
    <div class="kv">
    <div><span>Status:</span><span style="color:{v["color"]}">{v["status"]}</span></div>
    <div><span>Total orang terdeteksi:</span><span>{n_helm + n_no}</span></div>
    <div><span>Sumber:</span><span>{source}</span></div>
    <div><span>Waktu inferensi:</span><span>{result.elapsed_ms:.0f} ms · imgsz {result.imgsz}</span></div>
    {extra_rows}
    <div><span>Waktu:</span><span>{when}</span></div>
    </div>"""


def _status_panel(result) -> None:
    with st.container(key="card_status"):
        html('<div class="status-eyebrow">STATUS KLASIFIKASI AKHIR</div>')
        if result is None:
            html(f"""<div class="verdict v-idle"><div class="badge-icon">{icon("scan")}</div>
            <div><div class="v-title">MENUNGGU INPUT</div>
            <div class="v-sub">Jalankan pipeline untuk melihat hasil klasifikasi</div></div></div>
            <div class="kv"><div><span>Status:</span><span>—</span></div>
            <div><span>Sumber:</span><span>{st.session_state.get("det_source", "—")}</span></div>
            <div><span>Waktu:</span><span>—</span></div></div>""")
            return

        html(_verdict_html(result, st.session_state.det_source,
                           storage.format_time(st.session_state.det_time)))

    b1, b2 = st.columns(2)
    with b1, st.container(key="soft_rerun"):
        st.button("Deteksi Ulang", icon=":material/refresh:", on_click=_run_pipeline, width="stretch")
    saved = st.session_state.get("det_saved")
    b2.button("Tersimpan" if saved else "Simpan", type="primary",
              icon=":material/check:" if saved else ":material/save:",
              on_click=_save, disabled=bool(saved), width="stretch")
    if saved:
        st.success(f"Disimpan ke riwayat sebagai **{saved}**.", icon=":material/check_circle:")


def render() -> None:
    st.session_state.setdefault("mode", "Upload Gambar")
    st.session_state.setdefault("conf", 0.40)
    st.session_state.setdefault("imgsz", "Otomatis")
    st.session_state.setdefault("live_imgsz", 320)

    html('<div class="page-head"><h1>Deteksi Penggunaan Helm</h1>'
         '<span>Unggah gambar atau gunakan kamera untuk analisis.</span></div>')
    _mode_bar()
    if (st.session_state.get("mode") or "Upload Gambar") == "Kamera Perangkat":
        _live_section()
        return
    _input_area()

    result = st.session_state.get("det_result")
    left, right = st.columns([1.65, 1], gap="medium")
    with left:
        _viz_panel(result)
    with right:
        _status_panel(result)


# ---------------------------------------------------------------- live camera

def _live_detector() -> LiveDetector:
    if "live" not in st.session_state:
        st.session_state.live = LiveDetector(get_model())
    live = st.session_state.live
    live.conf = st.session_state.conf
    live.imgsz = st.session_state.live_imgsz
    opts = st.session_state.get("live_viz_opts")
    if opts is not None:
        live.show_box, live.show_score = "Bounding Box" in opts, "Skor" in opts
    return live


@st.fragment(run_every=1.0)
def _live_status() -> None:
    live: LiveDetector = st.session_state.live
    result, frame, fps, streaming = live.snapshot()
    with st.container(key="card_status_live"):
        html('<div class="status-eyebrow">STATUS KLASIFIKASI · LIVE</div>')
        if result is None:
            msg = ("Menunggu hasil deteksi pertama…" if streaming
                   else "Klik <b>Mulai Kamera</b> dan izinkan akses kamera di browser.")
            title = "MEMPROSES" if streaming else "KAMERA BELUM AKTIF"
            html(f"""<div class="verdict v-idle"><div class="badge-icon">{icon("camera")}</div>
            <div><div class="v-title">{title}</div><div class="v-sub">{msg}</div></div></div>""")
            return
        state = ('<span class="c-green">● Live</span>' if streaming
                 else '<span class="muted">■ Berhenti (hasil terakhir)</span>')
        html(_verdict_html(result, "Camera (live)", storage.format_time(storage.now()),
                           f"<div><span>Laju deteksi:</span><span>{fps:.1f} analisis/detik</span></div>"
                           f"<div><span>Stream:</span><span>{state}</span></div>"))

    if st.button("Simpan Frame", type="primary", icon=":material/save:", width="stretch",
                 key="live_save", help="Simpan frame terakhir yang dianalisis beserta hasilnya ke riwayat"):
        rec = storage.save(Image.fromarray(frame), result, "Camera", storage.now())
        st.toast(f"Frame disimpan sebagai {rec['code']}", icon=":material/check_circle:")


def _live_section() -> None:
    with st.container(key="card_input"):
        c1, c2 = st.columns([3, 1], vertical_alignment="center")
        with c1:
            html(f"""<div class="panel-title">{icon("film")} Deteksi Real-time dari Kamera</div>
            <div class="muted" style="font-size:.82rem">Klik <b>Mulai Kamera</b>, setiap frame dianalisis
            terus-menerus tanpa perlu mengambil foto. Kotak deteksi diperbarui secepat CPU mampu,
            video tetap berjalan lancar.</div>""")
        with c2.popover("Pengaturan Model", icon=":material/tune:", width="stretch"):
            st.slider("Ambang confidence", 0.05, 0.95, key="conf", step=0.05,
                      help="Kotak di bawah ambang ini diabaikan. Notebook memakai 0.40.")
            st.select_slider("Ukuran input live (imgsz)", [256, 320, 416, 480, 640], key="live_imgsz",
                             help="Lebih kecil = lebih cepat. 320 cocok untuk webcam close-up; "
                                  "naikkan jika objek jauh/kecil.")

    live = _live_detector()

    def on_frame(frame: av.VideoFrame) -> av.VideoFrame:
        out = live.process(frame.to_ndarray(format="rgb24"))
        return av.VideoFrame.from_ndarray(out, format="rgb24")

    left, right = st.columns([1.65, 1], gap="medium")
    with left, st.container(key="card_viz"):
        h1, h2 = st.columns([1.6, 1], vertical_alignment="center")
        with h1:
            html(f'<div class="panel-title">{icon("layers")} Visualisasi Anotasi Live</div>')
        with h2:
            st.pills("Tampilan", ["Bounding Box", "Skor"], selection_mode="multi",
                     default=["Bounding Box", "Skor"], key="live_viz_opts", label_visibility="collapsed")
        webrtc_streamer(
            key="helmet-live",
            mode=WebRtcMode.SENDRECV,
            video_frame_callback=on_frame,
            media_stream_constraints={"video": {"width": {"ideal": 640}, "height": {"ideal": 480}},
                                      "audio": False},
            async_processing=True,
            translations={
                "start": "Mulai Kamera", "stop": "Hentikan", "select_device": "Pilih Kamera",
                "media_api_not_available": "Browser tidak mendukung akses kamera",
                "device_ask_permission": "Izinkan akses kamera di browser",
                "device_not_available": "Kamera tidak ditemukan",
                "device_access_denied": "Akses kamera ditolak",
            },
        )
    with right:
        _live_status()
