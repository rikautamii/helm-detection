"""Global CSS that re-skins Streamlit to match the Helmet Detection AI mockup."""

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

:root {
  --blue: #1250DC;
  --blue-dark: #0B3FB5;
  --blue-soft: #E6EDFE;
  --bg: #F5F6FB;
  --bg-tint: #EEF0FA;
  --surface: #FFFFFF;
  --border: #E3E6F0;
  --text: #121829;
  --muted: #5B6275;
  --green: #0B7A4B;
  --green-soft: #DDF5E8;
  --red: #C42032;
  --red-soft: #FDE3E5;
  --mono: 'JetBrains Mono', ui-monospace, Consolas, monospace;
}

html, body, .stApp, [data-testid="stAppViewContainer"] {
  font-family: 'Inter', system-ui, sans-serif;
  background: var(--bg);
  color: var(--text);
}
[data-testid="stHeader"], [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"],
[data-testid="stToolbar"], [data-testid="stDecoration"], #MainMenu, footer { display: none !important; }

.block-container, [data-testid="stMainBlockContainer"] {
  max-width: 1200px;
  padding: 0 1.25rem 1.5rem 1.25rem;
}
h1, h2, h3, h4 { font-family: 'Inter', sans-serif; color: var(--text); letter-spacing: -0.01em; }
/* Streamlit pulls every markdown block up by -1rem; our raw-HTML blocks must keep their real height */
[data-testid="stMarkdownContainer"] { margin-bottom: 0 !important; }
/* the injected <style> block still takes a flex slot + gap above the navbar */
[data-testid="stElementContainer"]:has(> [data-testid="stMarkdown"] style:only-child) { display: none; }
button:disabled { opacity: .5; cursor: not-allowed; }
.stButton button p { white-space: nowrap; }

/* ---------- buttons ---------- */
.stButton > button, .stDownloadButton > button {
  border-radius: 4px;
  font-weight: 600;
  font-size: .85rem;
  min-height: 2.25rem;
  box-shadow: none;
}
[data-testid="stBaseButton-primary"] { background: var(--blue); border-color: var(--blue); color: #fff; }
[data-testid="stBaseButton-primary"]:hover { background: var(--blue-dark); border-color: var(--blue-dark); color: #fff; }
[data-testid="stBaseButton-secondary"] { background: var(--surface); border: 1px solid var(--border); color: var(--text); }
[data-testid="stBaseButton-secondary"]:hover { border-color: var(--blue); color: var(--blue); }
.soft-btn [data-testid="stBaseButton-secondary"],
[class*="st-key-soft"] [data-testid="stBaseButton-secondary"] { background: var(--blue-soft); border-color: transparent; color: var(--blue); }

/* ---------- top nav ---------- */
.st-key-topnav {
  position: sticky; top: 0; z-index: 999;
  /* full-bleed white bar without changing the element's own width */
  background: var(--surface);
  box-shadow: 0 0 0 100vmax var(--surface), 0 1px 0 100vmax var(--border);
  clip-path: inset(0 -100vmax -1px -100vmax);
  margin-bottom: 1.5rem;
  padding: .55rem 0;
}
.st-key-topnav { flex-wrap: wrap; }
.st-key-navavatar, [data-testid="stLayoutWrapper"]:has(> .st-key-navavatar) { margin-left: auto; }
.brand { font-weight: 700; font-size: .95rem; line-height: 1.15; padding-right: 1rem; border-right: 1px solid var(--border); }
.st-key-topnav [data-testid="stBaseButton-tertiary"],
.st-key-topnav [data-testid="stBaseButton-primary"] {
  border-radius: 4px 4px 0 0; padding: .4rem .8rem; font-weight: 500; min-height: 2.4rem;
  white-space: nowrap; color: var(--muted); border: none; border-bottom: 2px solid transparent;
}
.st-key-topnav [data-testid="stBaseButton-tertiary"]:hover { color: var(--blue); background: var(--bg-tint); }
.st-key-topnav [data-testid="stBaseButton-primary"] {
  background: var(--blue-soft); color: var(--blue); border-bottom-color: var(--blue); font-weight: 600;
}
.avatar {
  width: 34px; height: 34px; border-radius: 50%; background: var(--blue); color: #fff;
  display: flex; align-items: center; justify-content: center; margin-left: auto;
}

/* ---------- generic cards & labels ---------- */
.eyebrow { font-family: var(--mono); font-size: .7rem; letter-spacing: .08em; color: var(--blue); text-transform: uppercase; margin-bottom: .2rem; }
.section-title { font-size: 1.55rem; font-weight: 700; margin: 0 0 1rem 0; }
.card {
  background: var(--surface); border: 1px solid var(--border); border-radius: 6px; padding: 1.1rem 1.15rem;
}
[class*="st-key-card"] {
  background: var(--surface); border: 1px solid var(--border); border-radius: 6px; padding: 1rem 1.15rem;
}
.icon-tile {
  width: 36px; height: 36px; border-radius: 6px; background: var(--blue-soft); color: var(--blue);
  display: flex; align-items: center; justify-content: center; margin-bottom: .9rem;
}
.muted { color: var(--muted); }
.mono { font-family: var(--mono); }

/* ---------- home ---------- */
.st-key-hero {
  background: var(--bg-tint); box-shadow: 0 0 0 100vmax var(--bg-tint); clip-path: inset(0 -100vmax);
  margin-top: -1.5rem; padding: 1.25rem 0 1.5rem 0;
}
.hero-title { font-size: 2.3rem; font-weight: 800; line-height: 1.1; margin: .5rem 0 .6rem; letter-spacing: -0.02em; }
.hero-sub { color: var(--muted); font-size: 1rem; max-width: 30rem; margin-bottom: 1rem; }
.link-btn {
  display: inline-flex; white-space: nowrap; align-items: center; gap: .4rem; height: 2.25rem; padding: 0 .9rem;
  background: var(--surface); border: 1px solid var(--border); border-radius: 4px;
  color: var(--text) !important; font-weight: 600; font-size: .85rem; text-decoration: none !important;
}
.link-btn:hover { border-color: var(--blue); color: var(--blue) !important; }
.preview {
  background: var(--surface); border: 1px solid var(--border); border-radius: 6px; overflow: hidden;
}
.preview-head {
  display: flex; justify-content: space-between; align-items: center; padding: .4rem .7rem;
  font-family: var(--mono); font-size: .72rem; border-bottom: 1px solid var(--border);
}
.preview img { display: block; width: 100%; height: 340px; object-fit: cover; }
.live { color: var(--green); }
.live::before { content: '●'; margin-right: .3rem; }
.feature h4 { font-size: .95rem; margin: 0 0 .3rem; font-weight: 700; }
.feature p { font-size: .85rem; color: var(--muted); margin: 0; }
.step { text-align: center; position: relative; padding-top: 1.5rem; height: 100%; }
.step-num {
  position: absolute; top: -12px; left: 50%; transform: translateX(-50%);
  background: var(--blue); color: #fff; font-size: .75rem; font-weight: 600;
  width: 24px; height: 24px; border-radius: 5px; display: flex; align-items: center; justify-content: center;
}
.step-icon { color: var(--blue); }
.step h3 { font-size: 1.3rem; font-weight: 600; margin: .4rem 0 .5rem; }
.step p { font-size: .85rem; color: var(--muted); margin: 0; }
.st-key-cta {
  background: var(--surface); border: 1px solid var(--border); border-radius: 6px; padding: .6rem .9rem;
}
.cta-label { display: flex; align-items: center; gap: .75rem; font-weight: 600; }
.cta-label .icon-tile { margin: 0; border-radius: 50%; }

/* ---------- page header bar ---------- */
.page-head {
  display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: .5rem;
  border-bottom: 1px solid var(--border); padding-bottom: 1rem; margin-bottom: .25rem;
}
.page-head h1 { font-size: 1.45rem; font-weight: 700; margin: 0; padding: 0; display: flex; align-items: center; gap: .6rem; }
.page-head h1::before { content: ''; width: 8px; height: 8px; background: var(--blue); display: inline-block; }
.page-head span { color: var(--muted); font-size: .9rem; }

/* ---------- detection page ---------- */
.st-key-modebar [data-testid="stHorizontalBlock"] { align-items: center; }
.sample-label { font-family: var(--mono); font-size: .7rem; letter-spacing: .08em; color: var(--muted); text-align: right; }
.st-key-sample_helmet button, .st-key-case_a button {
  background: var(--green-soft) !important; color: var(--green) !important; border: none !important;
  font-family: var(--mono); font-size: .75rem !important;
}
.st-key-sample_nohelmet button, .st-key-case_b button {
  background: var(--red-soft) !important; color: var(--red) !important; border: none !important;
  font-family: var(--mono); font-size: .75rem !important;
}
.st-key-case_a.active button { background: var(--green) !important; color: #fff !important; }
[data-testid="stFileUploaderDropzone"] {
  background: var(--surface); border: 1px dashed #C9CFE0; border-radius: 6px; padding: 1.5rem;
}
.panel-title { font-weight: 700; font-size: 1rem; display: flex; align-items: center; gap: .5rem; }
.empty-viz {
  height: 380px; border: 1px dashed #C9CFE0; border-radius: 4px; background: var(--bg);
  display: flex; flex-direction: column; gap: .4rem; align-items: center; justify-content: center;
  color: var(--muted); font-size: .9rem; text-align: center;
}
.status-eyebrow { font-family: var(--mono); font-size: .7rem; letter-spacing: .08em; color: var(--muted); margin-bottom: .6rem; }
.verdict { display: flex; align-items: center; gap: .75rem; padding: .75rem; border-radius: 5px; }
.verdict .badge-icon { width: 34px; height: 34px; border-radius: 6px; display: flex; align-items: center; justify-content: center; color: #fff; flex-shrink: 0; }
.verdict .v-title { font-weight: 800; font-size: 1.15rem; line-height: 1.1; }
.verdict .v-sub { font-size: .78rem; color: var(--muted); }
.verdict .v-tag { margin-left: auto; font-family: var(--mono); font-size: .68rem; padding: .2rem .45rem; border-radius: 3px; background: rgba(255,255,255,.75); }
.v-helmet { background: var(--green-soft); } .v-helmet .badge-icon { background: var(--green); } .v-helmet .v-title, .v-helmet .v-tag { color: var(--green); }
.v-no_helmet { background: var(--red-soft); } .v-no_helmet .badge-icon { background: var(--red); } .v-no_helmet .v-title, .v-no_helmet .v-tag { color: var(--red); }
.v-none, .v-idle { background: var(--bg-tint); } .v-none .badge-icon, .v-idle .badge-icon { background: #8A91A6; } .v-none .v-title, .v-idle .v-title { color: var(--muted); }
.conf-row { display: flex; justify-content: space-between; font-size: .82rem; font-weight: 600; margin: 1rem 0 .35rem; }
.conf-row b { font-size: 1.1rem; }
.conf-tag { font-family: var(--mono); font-size: .68rem; margin-left: .3rem; }
.count-grid { display: grid; grid-template-columns: 1fr 1fr; gap: .6rem; margin-top: .75rem; }
.count-tile { border: 1px solid var(--border); border-radius: 5px; padding: .55rem .75rem; display: flex; flex-direction: column; }
.count-tile span { font-family: var(--mono); font-size: .68rem; letter-spacing: .05em; text-transform: uppercase; }
.count-tile b { font-size: 1.9rem; line-height: 1.1; font-weight: 700; }
.count-tile small { font-size: .72rem; color: var(--muted); }
.ct-helmet { background: var(--green-soft); border-color: transparent; } .ct-helmet span, .ct-helmet b { color: var(--green); }
.ct-no_helmet { background: var(--red-soft); border-color: transparent; } .ct-no_helmet span, .ct-no_helmet b { color: var(--red); }
.bar { height: 8px; background: var(--bg-tint); border-radius: 4px; overflow: hidden; }
.bar > div { height: 100%; border-radius: 4px; }
.kv { margin-top: 1rem; border: 1px solid var(--border); border-radius: 4px; }
.kv div { display: flex; justify-content: space-between; padding: .55rem .75rem; font-size: .8rem; border-bottom: 1px solid var(--border); }
.kv div:last-child { border-bottom: none; }
.kv span:first-child { color: var(--muted); }
.kv span:last-child { font-family: var(--mono); font-weight: 600; text-align: right; }

/* ---------- history ---------- */
.hist-head { display: flex; justify-content: space-between; align-items: center; }
.hist-head h1 { font-size: 2.1rem; font-weight: 800; margin: 0; padding: 0; }
.stat { background: var(--surface); border: 1px solid var(--border); border-radius: 6px; padding: 1rem 1.1rem; height: 100%; }
.stat .s-label { font-family: var(--mono); font-size: .7rem; letter-spacing: .06em; display: flex; justify-content: space-between; color: var(--muted); }
.stat .s-value { font-size: 2.3rem; font-weight: 700; line-height: 1.2; margin-top: .6rem; }
.stat .s-value small { font-family: var(--mono); font-size: .72rem; font-weight: 600; margin-left: .4rem; }
.c-green { color: var(--green) !important; } .c-red { color: var(--red) !important; } .c-blue { color: var(--blue) !important; }
.st-key-card_table { padding: 0; overflow: hidden; }
.st-key-card_table > div > [data-testid="stVerticalBlock"] { gap: 0; }
.st-key-table_toolbar { padding: .9rem 1rem; }
.st-key-table_rows [data-testid="stHorizontalBlock"] {
  align-items: center; padding: .45rem 1rem; border-top: 1px solid var(--border); gap: .75rem;
}
.st-key-table_rows [data-testid="stHorizontalBlock"]:first-child { background: var(--bg-tint); }
.th { font-family: var(--mono); font-size: .72rem; letter-spacing: .05em; color: var(--muted); text-transform: uppercase; }
.td-id { font-weight: 700; font-size: .85rem; }
.td-time { font-family: var(--mono); font-size: .78rem; color: var(--muted); }
.td-src { font-size: .82rem; display: flex; align-items: center; gap: .3rem; }
.pill { display: inline-flex; align-items: center; gap: .3rem; font-size: .75rem; font-weight: 600; padding: .15rem .45rem; border-radius: 3px; }
.pill::before { content: '●'; font-size: .55rem; }
.pill-helmet { background: var(--green-soft); color: var(--green); }
.pill-no_helmet { background: var(--red-soft); color: var(--red); }
.pill-none { background: var(--bg-tint); color: var(--muted); }
.st-key-table_rows [data-testid="stBaseButton-secondary"] {
  background: var(--blue-soft); border: none; color: var(--blue); min-height: 1.8rem; padding: .15rem .7rem; font-size: .8rem;
}
.st-key-table_footer { padding: .6rem 1rem; background: var(--bg-tint); border-top: 1px solid var(--border); }
.st-key-table_footer [data-testid="stHorizontalBlock"] { align-items: center; }
.st-key-table_footer button { min-height: 1.8rem; padding: .1rem .6rem; font-size: .78rem; }

/* ---------- footer ---------- */
.app-footer {
  display: flex; justify-content: space-between; font-family: var(--mono); font-size: .72rem; color: var(--muted);
  border-top: 1px solid var(--border); margin-top: 2rem; padding-top: 1rem;
}

[data-testid="stSegmentedControl"] button { font-family: var(--mono); font-size: .78rem; }
[data-baseweb="tab-list"] { gap: .25rem; }

@media (max-width: 640px) {
  .hero-title { font-size: 1.8rem; }
  .preview img { height: 220px; }
  .brand { border-right: none; }
}
</style>
"""
