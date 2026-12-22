import html
from contextlib import contextmanager
import streamlit as st
from concurrent.futures import ThreadPoolExecutor
from dotenv import load_dotenv
from providers.registry import get_providers

load_dotenv(override=True)
st.set_page_config(page_title="PolyGen — One Portal, Every Model", layout="wide")
# ---------------------------------------------------------------------------
# UI layer (presentation only)
# ---------------------------------------------------------------------------
CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@500;700&display=swap');
:root {
    --bg: #05070e; --bg2: #0a0f1f;
    --cyan: #00f0ff; --violet: #7c3aed; --emerald: #10b981; --amber: #fbbf24;
    --panel: rgba(14,21,42,0.55); --border: rgba(0,240,255,0.18);
    --text: #e6ecff; --muted: #8b9ac0;
    --sans: 'Space Grotesk', 'Inter', system-ui, sans-serif;
    --mono: 'JetBrains Mono', ui-monospace, 'SFMono-Regular', Menlo, monospace;
}
.stApp { background: radial-gradient(ellipse at 50% 0%, var(--bg2), var(--bg) 70%); color: var(--text); }
.stApp, .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp input, .stApp textarea, .stApp button { font-family: var(--sans); }
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp p, .stApp li,
.stApp label, .stApp [data-testid="stWidgetLabel"] { color: var(--text); }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p { color: var(--muted); }
header[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 2.4rem; padding-bottom: 1.5rem; max-width: 1400px; }

/* ---------- Deep space: drifting orbs + perspective grid floor ---------- */
.stApp::before {
    content: ""; position: fixed; inset: -20%; pointer-events: none; z-index: 0;
    background:
        radial-gradient(circle at 22% 28%, rgba(0,240,255,0.13), transparent 26%),
        radial-gradient(circle at 78% 22%, rgba(124,58,237,0.24), transparent 30%),
        radial-gradient(circle at 62% 78%, rgba(16,185,129,0.14), transparent 28%);
    animation: drift 20s ease-in-out infinite;
}
.stApp::after {
    content: ""; position: fixed; left: -50%; width: 200%; bottom: 0; height: 60vh;
    pointer-events: none; z-index: 0; display: block;
    background:
        repeating-linear-gradient(90deg, rgba(0,240,255,0.32) 0 2px, transparent 2px 60px),
        repeating-linear-gradient(0deg, rgba(124,58,237,0.60) 0 2px, transparent 2px 60px);
    transform: perspective(420px) rotateX(62deg); transform-origin: bottom;
    -webkit-mask-image: linear-gradient(to top, #000, transparent 85%);
    mask-image: linear-gradient(to top, #000, transparent 85%);
    animation: floor 3s linear infinite;
}
[data-testid="stAppViewContainer"] { position: relative; z-index: 1; }

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"] {
    background: rgba(8,12,26,0.88); backdrop-filter: blur(16px);
    border-right: 1px solid var(--border);
}
section[data-testid="stSidebar"] hr { margin: 0.6rem 0; border-color: var(--border); }
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: 0.6rem; }
section[data-testid="stSidebar"] [data-testid="stHeading"] { margin-bottom: .35rem; }
section[data-testid="stSidebar"] h2, section[data-testid="stSidebar"] h3 { font-size: 1rem; padding: 0.2rem 0; }

/* ---------- Inputs ---------- */
.stTextArea textarea, [data-baseweb="select"] > div, [data-baseweb="textarea"],
[data-baseweb="base-input"], [data-testid="stFileUploaderDropzone"],
[data-testid="stSelectbox"] [role="group"] {
    background-color: #0b1124 !important; color: var(--text) !important;
    border-color: var(--border) !important; border-radius: 10px !important;
}
[data-baseweb="textarea"]:focus-within { border-color: var(--cyan) !important; box-shadow: 0 0 16px rgba(0,240,255,0.25); }
.stTextArea textarea::placeholder { color: #5b6a90 !important; }
[data-testid="stSelectbox"] input, [data-testid="stSelectbox"] svg, [data-baseweb="select"] * { color: var(--text) !important; }
[data-baseweb="popover"] > div, [data-baseweb="menu"], [data-testid="stSelectboxVirtualDropdown"], [role="listbox"] { background-color: #0b1124 !important; }
[role="option"], [role="option"] * { color: var(--text) !important; }
[data-testid="stFileUploaderDropzone"] * { color: var(--muted) !important; }
pre, code { background-color: #0b1124 !important; font-family: var(--mono) !important; }

/* ---------- Buttons and tabs ---------- */
.stButton > button, [data-testid="stFileUploaderDropzone"] button {
    background: var(--panel); color: var(--text); border: 1px solid var(--border);
    border-radius: 10px; font-weight: 600; transition: transform .18s, box-shadow .18s, border-color .18s;
}
.stButton > button:hover { border-color: var(--cyan); color: #fff; transform: translateY(-2px); box-shadow: 0 0 18px rgba(0,240,255,0.25); }
.stButton > button:active { transform: scale(.98); }
.stButton > button[kind="primary"] {
    background: linear-gradient(90deg, #7c3aed, #0891b2, #059669, #7c3aed); background-size: 300% 100%;
    border: 0; color: #fff; box-shadow: 0 6px 24px rgba(124,58,237,0.45); animation: flow 6s linear infinite;
}
.stButton > button[kind="primary"] p { color: #fff; letter-spacing: .04em; }
[data-testid="stTabs"] [role="tab"] p { color: var(--muted); font-weight: 600; }
[data-testid="stTabs"] [role="tab"][aria-selected="true"] p { color: var(--cyan); text-shadow: 0 0 12px rgba(0,240,255,0.6); }

/* ---------- Floating 3D glass panels ---------- */
[class*="st-key-card_"], [data-testid="stExpander"] details {
    position: relative; background: var(--panel);
    border: 1px solid var(--border) !important; border-radius: 16px !important;
    backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px);
    box-shadow: 0 2px 4px rgba(0,0,0,0.4), 0 18px 40px rgba(0,0,0,0.45), inset 0 1px 0 rgba(255,255,255,0.06);
}
[class*="st-key-card_"] { animation: rise .55s cubic-bezier(.2,.8,.2,1) backwards; transition: transform .3s, box-shadow .3s, border-color .3s; }
[class*="st-key-card_"]:hover:not(:focus-within) {
    transform: perspective(1000px) translateY(-4px) rotateX(2deg);
    border-color: rgba(0,240,255,0.55) !important;
    box-shadow: 0 28px 55px rgba(0,0,0,0.55), 0 0 26px rgba(0,240,255,0.18);
}
[class*="st-key-card_cmp"]::before {
    content: ""; position: absolute; top: -1px; left: 14px; right: 14px; height: 3px; border-radius: 3px;
    background: linear-gradient(90deg, var(--violet), var(--cyan), var(--emerald), var(--violet));
    background-size: 300% 100%; box-shadow: 0 0 14px var(--cyan); animation: flow 4s linear infinite;
}
[class*="st-key-card_cmp1"], [class*="st-key-card_cfg1"] { animation-delay: .12s; }
[class*="st-key-card_cmp2"], [class*="st-key-card_cfg2"] { animation-delay: .24s; }
[class*="st-key-card_cmp"][class*="_win"] { border-color: rgba(16,185,129,0.8) !important; animation: rise .55s ease backwards, winglow 2.2s ease-in-out .6s infinite; }

/* ---------- Hero ---------- */
.hero {
    position: relative; overflow: hidden; display: flex; justify-content: space-between; align-items: center; gap: 16px;
    padding: 0.8rem 1.4rem 1rem; border-radius: 18px; border: 1px solid var(--border);
    background: rgba(12,18,38,0.6); backdrop-filter: blur(16px);
    box-shadow: 0 18px 40px rgba(0,0,0,0.45); animation: rise .7s ease backwards;
}
.hero h1 {
    margin: 0; padding: 0; font-size: 2.3rem; font-weight: 700; letter-spacing: .02em;
    background: linear-gradient(90deg, var(--cyan), #a78bfa, #34d399, var(--cyan)); background-size: 300% auto;
    -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent;
    animation: flow 7s linear infinite;
}
.hero p { margin: 0; color: var(--muted); font-size: .9rem; }
.online { margin-top: 6px; font-family: var(--mono); font-size: .72rem; letter-spacing: .1em; color: #6ee7b7; }
.energy { position: absolute; left: 0; right: 0; bottom: 0; height: 3px; background: rgba(0,240,255,0.12); }
.energy::after { content: ""; position: absolute; top: 0; bottom: 0; width: 28%; background: linear-gradient(90deg, transparent, var(--cyan), var(--violet), transparent); box-shadow: 0 0 16px var(--cyan); animation: sweep 2.8s linear infinite; }

/* 3D gyroscope */
.gyro { position: relative; width: 70px; height: 70px; flex: none; transform-style: preserve-3d; perspective: 300px; }
.gyro i { position: absolute; inset: 0; border-radius: 50%; border: 2px solid var(--cyan); box-shadow: 0 0 10px rgba(0,240,255,0.5); animation: orbit-x 3s linear infinite; }
.gyro i:nth-child(2) { border-color: var(--violet); animation: orbit-y 4s linear infinite; }
.gyro i:nth-child(3) { border-color: var(--emerald); inset: 10px; animation: orbit-z 2.2s linear infinite; }
.gyro b { position: absolute; inset: 29px; border-radius: 50%; background: var(--cyan); box-shadow: 0 0 18px 6px rgba(0,240,255,0.5); }

/* ---------- Pipeline loader ---------- */
.pipe {
    display: flex; align-items: center; gap: 22px; padding: 18px 22px; margin-bottom: .8rem;
    border-radius: 16px; border: 1px solid rgba(0,240,255,0.45); background: rgba(10,16,34,0.85);
    box-shadow: 0 0 30px rgba(0,240,255,0.15); animation: rise .3s ease backwards;
}
.pipe .body { flex: 1; min-width: 0; }
.pipe .title { font-weight: 700; }
.pipe .detail { font-family: var(--mono); font-size: .75rem; color: var(--muted); }
.stages { display: flex; justify-content: space-between; margin: 10px 0 6px; font-family: var(--mono); font-size: .75rem; }
.stages span { opacity: .3; animation: stage 3s ease-in-out infinite; }
.stages span:nth-child(2) { animation-delay: 1s; } .stages span:nth-child(3) { animation-delay: 2s; }
.rail { position: relative; height: 6px; border-radius: 9px; background: rgba(148,163,184,0.14); overflow: hidden; }
.rail::after { content: ""; position: absolute; top: 0; bottom: 0; width: 35%; border-radius: 9px; background: linear-gradient(90deg, var(--violet), var(--cyan), var(--emerald)); animation: sweep 1.4s linear infinite; }

/* ---------- Reroute banner ---------- */
.reroute { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; padding: 10px 14px; margin-bottom: .7rem; border-radius: 12px;
    border: 1px solid var(--amber); background: rgba(251,191,36,0.09); font-family: var(--mono); font-size: .8rem; animation: alarm 1.6s ease-in-out infinite; }
.reroute .from { color: #fcd34d; text-decoration: line-through; }
.reroute .to { color: var(--cyan); font-weight: 700; }
.hop { position: relative; flex: 1; min-width: 60px; height: 2px; background: linear-gradient(90deg, var(--amber), var(--cyan)); }
.hop::after { content: ""; position: absolute; top: -4px; width: 10px; height: 10px; border-radius: 50%; background: #fff; box-shadow: 0 0 12px 3px var(--cyan); animation: travel 1.3s linear infinite; }

/* ---------- Badges, status, metrics ---------- */
.badge { display: inline-block; padding: 2px 10px; border-radius: 999px; font-size: .7rem; font-weight: 700; border: 1px solid; white-space: nowrap; }
.badge.ok { color: #6ee7b7; border-color: rgba(16,185,129,0.5); background: rgba(16,185,129,0.10); }
.badge.off { color: #64748b; border-color: rgba(100,116,139,0.35); background: rgba(100,116,139,0.08); }
.badge.fast { color: #031016; border-color: var(--cyan); background: var(--cyan); box-shadow: 0 0 14px var(--cyan); animation: float 1.8s ease-in-out infinite; }
.badge.cheap { color: #6ee7b7; border-color: var(--emerald); background: rgba(16,185,129,0.14); }
.badge.win { color: #fde68a; border-color: rgba(253,230,138,0.6); background: rgba(250,204,21,0.14); }
.badge.warn { color: #fdba74; border-color: rgba(253,186,116,0.45); background: rgba(249,115,22,0.12); }
.badge.err { color: #fca5a5; border-color: rgba(252,165,165,0.45); background: rgba(239,68,68,0.12); }
.status-row { display: flex; justify-content: space-between; align-items: center; gap: 8px; padding: 5px 10px; margin-bottom: 5px; border-radius: 10px; border: 1px solid var(--border); background: var(--panel); font-size: .82rem; }
.status-row > span:first-child { color: var(--text); }
.dot { display: inline-block; width: 8px; height: 8px; margin-right: 8px; border-radius: 50%; background: #475569; }
.dot.on { background: var(--emerald); animation: pulse 1.6s ease-out infinite; }
.metrics { display: grid; grid-template-columns: minmax(0,1fr) minmax(0,.9fr) minmax(0,1.25fr); gap: 6px; margin: .4rem 0 .6rem; }
.metric { padding: 8px 6px; border-radius: 12px; border: 1px solid var(--border); background: rgba(5,9,20,0.6); animation: rise .5s ease backwards; }
.metric:nth-child(2) { animation-delay: .12s; } .metric:nth-child(3) { animation-delay: .24s; }
.metric span.k { display: block; font-size: .66rem; color: var(--muted); text-transform: uppercase; letter-spacing: .06em; }
.metric b { display: block; font-family: var(--mono); font-size: .8rem; color: var(--cyan); overflow-wrap: anywhere; }
@property --n { syntax: '<integer>'; initial-value: 0; inherits: false; }
.count { --n: var(--to); counter-reset: n var(--n); animation: count 1.2s cubic-bezier(.2,.8,.2,1); }
.count::after { content: counter(n) var(--unit, ""); }

/* ---------- Race, empty state, toast ---------- */
.race { margin: .6rem 0; padding: 12px 16px; border-radius: 16px; border: 1px solid var(--border); background: var(--panel); backdrop-filter: blur(16px); }
.lane { display: grid; grid-template-columns: 240px 1fr 80px; gap: 10px; align-items: center; margin-top: 6px; font-family: var(--mono); font-size: .78rem; }
.lane .name { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.track { height: 9px; border-radius: 99px; background: rgba(148,163,184,0.12); overflow: hidden; }
.bar { height: 100%; border-radius: 99px; background: linear-gradient(90deg, var(--violet), var(--cyan)); box-shadow: 0 0 10px var(--cyan); animation: grow 1.3s cubic-bezier(.2,.8,.2,1) backwards; }
.cmp-head { height: 112px; overflow: hidden; }
.cmp-head .prov { font-size: 1.05rem; font-weight: 700; }
.cmp-head .model { font-family: var(--mono); font-size: .72rem; color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.cmp-head .badges { display: flex; gap: 6px; flex-wrap: wrap; margin-top: 8px; }
.empty { display: flex; flex-direction: column; align-items: center; gap: 14px; padding: 2rem 1rem; color: var(--muted); border: 1px dashed var(--border); border-radius: 16px; background: rgba(10,15,31,0.45); }
[data-testid="stToast"] { background: #101831 !important; border: 1px solid var(--amber); }
[data-testid="stToast"] * { color: var(--text) !important; }

/* ---------- Keyframes ---------- */
@keyframes drift { 0%,100% { transform: translate3d(-5%,-3%,0) scale(1); } 50% { transform: translate3d(5%,4%,0) scale(1.14); } }
@keyframes floor { to { background-position: 0 0, 0 60px; } }
@keyframes flow { to { background-position: 300% 0; } }
@keyframes rise { from { opacity: 0; transform: translateY(18px); } }
@keyframes sweep { from { left: -40%; } to { left: 110%; } }
@keyframes travel { from { left: 0; } to { left: calc(100% - 10px); } }
@keyframes pulse { 0% { box-shadow: 0 0 0 0 rgba(16,185,129,0.75); } 100% { box-shadow: 0 0 0 9px rgba(16,185,129,0); } }
@keyframes float { 50% { transform: translateY(-3px); } }
@keyframes winglow { 0%,100% { box-shadow: 0 0 14px rgba(16,185,129,0.25); } 50% { box-shadow: 0 0 40px rgba(16,185,129,0.6); } }
@keyframes alarm { 50% { box-shadow: 0 0 26px rgba(251,191,36,0.45); } }
@keyframes stage { 0%,30% { opacity: 1; color: var(--cyan); text-shadow: 0 0 10px var(--cyan); } 45%,100% { opacity: .3; } }
@keyframes orbit-x { from { transform: rotateY(25deg) rotateX(0); } to { transform: rotateY(25deg) rotateX(360deg); } }
@keyframes orbit-y { from { transform: rotateX(25deg) rotateY(0); } to { transform: rotateX(25deg) rotateY(360deg); } }
@keyframes orbit-z { from { transform: rotateX(62deg) rotateZ(0); } to { transform: rotateX(62deg) rotateZ(360deg); } }
@keyframes grow { from { width: 0; } }
@keyframes count { from { --n: 0; } }

@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after { animation: none !important; transition: none !important; }
}
</style>
"""

def badge(label: str, kind: str) -> str:
    return f'<span class="badge {kind}">{html.escape(label)}</span>'

GYRO = '<div class="gyro"><i></i><i></i><i></i><b></b></div>'

def metric_value(value, unit: str = "") -> str:
    # Whole numbers count up in CSS; anything else is shown as is.
    if type(value) is int:
        text = html.escape(f"{value}{unit}")
        return f"""<b class="count" style="--to:{value}; --unit:'{unit}'" title="{text}" aria-label="{text}"></b>"""
    return f"<b>{html.escape(f'{value}{unit}')}</b>"

def render_metrics(res):
    cells = [
        ("Latency", metric_value(res.latency_ms, " ms")),
        ("Tokens / Units", metric_value(res.tokens_or_units)),
        ("Est. Cost", f"<b>${res.estimated_cost_usd:.6f}</b>"),
    ]
    body = "".join(f'<div class="metric"><span class="k">{k}</span>{v}</div>' for k, v in cells)
    st.markdown(f'<div class="metrics">{body}</div>', unsafe_allow_html=True)

@contextmanager
def pipeline(title: str, detail: str):
    """Animated loader shown while the wrapped call runs. The stages loop; they are not real progress."""
    slot = st.empty()
    slot.markdown(
        f'<div class="pipe">{GYRO}<div class="body"><div class="title">{html.escape(title)}</div>'
        f'<div class="detail">{html.escape(detail)}</div>'
        '<div class="stages"><span>① Routing</span><span>② Executing</span><span>③ Normalizing</span></div>'
        '<div class="rail"></div></div></div>',
        unsafe_allow_html=True,
    )
    try:
        yield
    finally:
        slot.empty()

def reroute_banner(primary: str, res):
    st.markdown(
        f'<div class="reroute"><span>⚠️ REROUTED</span><span class="from">{html.escape(primary)} failed</span>'
        f'<span class="hop"></span><span class="to">{html.escape(str(res.provider))} active · {html.escape(str(res.model))}</span></div>',
        unsafe_allow_html=True,
    )

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
if "history" not in st.session_state:
    st.session_state.history = []

PROVIDERS = get_providers()

ready = sum(1 for p in PROVIDERS.values() if p.is_configured())
st.markdown(
    '<div class="hero"><div><h1>PolyGen</h1><p>One portal, every model. Multi-provider AI command center.</p>'
    f'<div class="online"><i class="dot on"></i>SYSTEM ONLINE • {ready}/{len(PROVIDERS)} ADAPTERS READY</div></div>'
    f'{GYRO}<div class="energy"></div></div>',
    unsafe_allow_html=True,
)

MODALITIES = {
    "Text": ["Chat", "QA", "Translation", "Code help"],
    "Audio": ["Speech to text", "Text to speech"],
    "Image": ["Image understanding", "Image generation"],
    "Video": ["Video generation", "Video summarising"],
}

def word_count(text: str) -> int:
    return len((text or "").split())

def summarise_with_limit(provider, model: str, text: str, target_words: int = 100):
    low, high = int(target_words * 0.9), int(target_words * 1.1)
    prompt = f"Summarise the following text in EXACTLY {target_words} words. Output ONLY the summary:\n\n{text}"
    resp = provider.run("Chat", model, prompt)
    wc = word_count(resp.text)
    if not (low <= wc <= high) and resp.text:
        action = "shorten" if wc > high else "expand"
        fix = f"This summary has {wc} words. {action.capitalize()} it to BETWEEN {low} and {high} words (target {target_words}). Output ONLY the summary:\n\n{resp.text}"
        resp = provider.run("Chat", model, fix)
    return resp, word_count(resp.text)

def run_with_fallback(prov_name: str, task: str, model: str, prompt: str, file_data=None):
    prov = PROVIDERS[prov_name]
    res = prov.run(task, model, prompt, file_data)
    if not res.error:
        return res

    fallback_order = ["Groq", "OpenAI", "Google Gemini"]
    for fb_name in fallback_order:
        if fb_name != prov_name and PROVIDERS[fb_name].is_configured() and task in PROVIDERS[fb_name].supported_tasks.get("Text", []):
            fb_model = "gpt-6-luna" if fb_name == "OpenAI" else ("gemini-2.5-flash" if fb_name == "Google Gemini" else "openai/gpt-oss-120b")
            fb = PROVIDERS[fb_name].run(task, fb_model, prompt, file_data)
            if not fb.error:
                fb.fallback_used = True
                return fb
            res.error = f"Primary ({prov_name}): {res.error}\nFallback ({fb_name}): {fb.error}"
            break
    return res

st.sidebar.header("Configuration")
modality = st.sidebar.selectbox("Modality", list(MODALITIES.keys()))
task = st.sidebar.selectbox("Task", MODALITIES[modality])

valid_provs = [p for p in PROVIDERS.values() if task in p.supported_tasks.get(modality, [])]
prov_labels = [f"{p.name}" if p.is_configured() else f"{p.name} (Not configured)" for p in valid_provs]
sel_label = st.sidebar.selectbox("Provider", prov_labels)
sel_prov = valid_provs[prov_labels.index(sel_label)]
sel_model = st.sidebar.selectbox("Model", sel_prov.list_models(task) or ["N/A"])

st.sidebar.divider()
st.sidebar.subheader("Summarise Settings")
sum_words = st.sidebar.slider("Target word count", 25, 500, 100)

st.sidebar.divider()
st.sidebar.subheader("Provider Status")
st.sidebar.markdown(
    "".join(
        f'<div class="status-row"><span><i class="dot{" on" if p.is_configured() else ""}"></i>{html.escape(p.name)}</span>'
        f'{badge("Configured", "ok") if p.is_configured() else badge("Not configured", "off")}</div>'
        for p in PROVIDERS.values()
    ),
    unsafe_allow_html=True,
)

tab1, tab2, tab3 = st.tabs(["Single Run", "Compare Mode (3+ Models)", "History"])

with tab1:
    in_col, out_col = st.columns([2, 3], gap="large")

    with in_col, st.container(border=True, key="card_input"):
        st.markdown(f"#### {modality} · {task}")
        st.caption(f"{sel_prov.name} / {sel_model}")
        uploaded = None
        if modality in ("Audio", "Image", "Video") and task in ("Speech to text", "Image understanding", "Video summarising"):
            uploaded = st.file_uploader(f"Upload {modality.lower()} file")
        prompt = st.text_area("Prompt", placeholder=f"Enter your {task} prompt...", height=180)
        run_clicked = st.button("Run", type="primary", width="stretch")

    with out_col:
        # The result is kept in session_state so the Summarise button still has it after its rerun.
        # It is shown only while the inputs that produced it are unchanged.
        run_key = (modality, task, sel_prov.name, sel_model, prompt, getattr(uploaded, "file_id", None))
        if run_clicked:
            st.session_state.pop("last_run", None)
            running = "Transcribing audio" if task == "Speech to text" else f"Running {task}"
            with pipeline(running, f"{sel_prov.name} / {sel_model}"):
                res = run_with_fallback(sel_prov.name, task, sel_model, prompt, uploaded)
            st.session_state.last_run = (run_key, res)
            if not res.error:
                if res.fallback_used:
                    st.toast(f"Fell back to {res.provider} ({res.model})", icon="⚠️")
                st.session_state.history.insert(0, {"modality": modality, "task": task, "provider": res.provider, "model": res.model, "prompt": prompt, "output": res.text})

        last = st.session_state.get("last_run")
        if not last or last[0] != run_key:
            st.markdown('<div class="empty">' + GYRO + '<div>Awaiting a task. Output and run metrics will appear here.</div></div>', unsafe_allow_html=True)
        else:
            res = last[1]
            if res.error:
                st.error(res.error)
            else:
                if res.fallback_used:
                    reroute_banner(sel_prov.name, res)
                render_metrics(res)
                if res.text or res.media_bytes:
                    with st.container(border=True, key="card_output"):
                        if res.text:
                            st.markdown(res.text)
                        if res.media_bytes:
                            if modality == "Audio":
                                st.audio(res.media_bytes, format="audio/mp3")
                            elif modality == "Image":
                                st.image(res.media_bytes)

                if res.text and st.button(f"Summarise output to {sum_words} words"):
                    with pipeline("Summarising", f"Target {sum_words} words (±10%)"):
                        s_prov = PROVIDERS["Groq"] if PROVIDERS["Groq"].is_configured() else sel_prov
                        s_model = "openai/gpt-oss-120b" if s_prov.name == "Groq" else sel_model
                        s_res, wc = summarise_with_limit(s_prov, s_model, res.text, sum_words)
                    st.info(f"**Summary ({wc} words / target {sum_words}):**\n\n{s_res.text}")

with tab2:
    st.caption("Send one prompt to 3 models simultaneously and compare latency, tokens, and cost.")
    cmp_prompt = st.text_area("Compare Prompt", key="cmp_prompt")
    configured_text = [p for p in PROVIDERS.values() if p.is_configured() and "Text" in p.supported_tasks]
    if len(configured_text) == 0:
        st.warning("Add at least one API key in .env (e.g., GEMINI_API_KEY, OPENAI_API_KEY) to run Compare Mode.")
    else:
        picks = []
        cols_cfg = st.columns(3)
        for i in range(3):
            with cols_cfg[i], st.container(border=True, key=f"card_cfg{i}"):
                default_idx = min(i, len(configured_text) - 1)
                p = st.selectbox(f"Model {i+1} Provider", [x.name for x in configured_text], index=default_idx, key=f"cp{i}")
                m_list = PROVIDERS[p].list_models("Chat")
                m = st.selectbox(f"Model {i+1}", m_list, key=f"cm{i}")
                picks.append((p, m))
        if st.button("Compare All 3", type="primary", width="stretch"):
            with pipeline("Running all 3 models in parallel", "  |  ".join(f"{p} / {m}" for p, m in picks)):
                with ThreadPoolExecutor(max_workers=3) as ex:
                    futures = [ex.submit(run_with_fallback, p, "Chat", m, cmp_prompt) for p, m in picks]
                    results = [f.result() for f in futures]

            # Badges rank successful runs only, and need at least two to compare.
            ok = [r for r in results if not r.error]
            best_ms = min((r.latency_ms for r in ok), default=None) if len(ok) > 1 else None
            best_cost = min((r.estimated_cost_usd for r in ok), default=None) if len(ok) > 1 else None

            out_cols = st.columns(3)
            for i, (col, res) in enumerate(zip(out_cols, results)):
                won = not res.error and res.latency_ms == best_ms and res.estimated_cost_usd == best_cost
                with col, st.container(border=True, key=f"card_cmp{i}_win" if won else f"card_cmp{i}"):
                    tags = []
                    if res.error:
                        tags.append(badge("Failed", "err"))
                    else:
                        fastest = res.latency_ms == best_ms
                        cheapest = res.estimated_cost_usd == best_cost
                        if fastest and cheapest:
                            tags.append(badge("🏆 Winner", "win"))
                        if fastest:
                            tags.append(badge("⚡ Fastest", "fast"))
                        if cheapest:
                            tags.append(badge("💲 Cheapest", "cheap"))
                        if res.fallback_used:
                            tags.append(badge("↪ Fallback", "warn"))
                            st.toast(f"Model {i+1} fell back to {res.provider} ({res.model})", icon="⚠️")
                    st.markdown(
                        f'<div class="cmp-head"><div class="prov">{html.escape(str(res.provider))}</div>'
                        f'<div class="model">{html.escape(str(res.model))}</div>'
                        f'<div class="badges">{"".join(tags)}</div></div>',
                        unsafe_allow_html=True,
                    )
                    with st.container(height=240, border=False):
                        if res.fallback_used and not res.error:
                            reroute_banner(picks[i][0], res)
                        if res.error:
                            st.error(res.error)
                        else:
                            st.write(res.text)
                    if not res.error:
                        render_metrics(res)
            if len(ok) > 1:
                slowest = max(r.latency_ms for r in ok) or 1
                lanes = "".join(
                    f'<div class="lane"><span class="name">{html.escape(f"{r.provider} · {r.model}")}</span>'
                    f'<div class="track"><div class="bar" style="width:{max(3, 100 * r.latency_ms / slowest):.0f}%"></div></div>'
                    f'<span>{r.latency_ms} ms</span></div>'
                    for r in sorted(ok, key=lambda r: r.latency_ms)
                )
                st.markdown(f'<div class="race"><b>🏁 Latency race</b> (shorter is faster){lanes}</div>', unsafe_allow_html=True)
                st.caption("Badges compare speed and estimated cost only, not answer quality. 🏆 means fastest and cheapest.")

with tab3:
    if not st.session_state.history:
        st.markdown('<div class="empty">No runs yet. Successful Single Run results are listed here.</div>', unsafe_allow_html=True)
    for h in st.session_state.history:
        with st.expander(f"[{h['modality']} / {h['task']}] {h['provider']} — {h['model']}"):
            st.markdown(f"**Prompt:** {h['prompt']}")
            st.markdown(f"**Output:** {h['output']}")
st.markdown("""
<style>
html, body, .stApp, [data-testid="stAppViewContainer"] {
    overflow-y: auto !important;
    overflow-x: hidden !important;
}
[data-testid="stSidebar"] > div:first-child,
[data-testid="stSidebarContent"],
[data-testid="stSidebarUserContent"] {
    overflow-y: auto !important;
    height: 100vh !important;
}
</style>
""", unsafe_allow_html=True)
with st.expander("🎬 Generate Video Summary (Runway ML)", expanded=False):
    raw_text = st.text_area("Paste text to summarize into a 5-second video:", key="vid_sum_input")
    if st.button("Summarize & Generate Video", key="vid_sum_btn") and raw_text.strip():
        runway = PROVIDERS.get("Runway ML")
        groq = PROVIDERS.get("Groq")
        if not runway or not runway.is_configured():
            st.error("Runway ML is not configured. Add RUNWAYML_API_SECRET to your Secrets.")
        else:
            with st.spinner("1/2 Condensing text into a visual scene prompt via Groq..."):
                scene_resp = groq.generate(
                    f"Convert the following text into a vivid 1-sentence visual scene description for an AI video generator (max 300 chars, no quotes):\n\n{raw_text}",
                    model="openai/gpt-oss-120b",
                )
                visual_prompt = scene_resp.text.strip()
            st.info(f"**Visual Prompt:** {visual_prompt}")

            with st.spinner("2/2 Rendering video with Runway ML (this usually takes 30–90s)..."):
                vid_resp = runway.generate_text_to_video(visual_prompt)

            if vid_resp.error:
                st.error(vid_resp.error)
            else:
                st.video(vid_resp.text)
                render_metrics(vid_resp)

with st.expander("🎬 Generate Video Summary (Runway ML)", expanded=False):
    raw_text = st.text_area("Paste text to summarize into a 5-second video:", key="vid_sum_input")
    if st.button("Summarize & Generate Video", key="vid_sum_btn") and raw_text.strip():
        runway = PROVIDERS.get("Runway ML")
        groq = PROVIDERS.get("Groq")
        if not runway or not runway.is_configured():
            st.error("Runway ML is not configured. Add RUNWAYML_API_SECRET to your Secrets.")
        else:
            with st.spinner("1/2 Condensing text into a visual scene prompt via Groq..."):
                scene_resp = groq.generate(
                    f"Convert the following text into a vivid 1-sentence visual scene description for an AI video generator (max 300 chars, no quotes):\n\n{raw_text}",
                    model="openai/gpt-oss-120b",
                )
                visual_prompt = scene_resp.text.strip()
            st.info(f"**Visual Prompt:** {visual_prompt}")

            with st.spinner("2/2 Rendering video with Runway ML (this usually takes 30–90s)..."):
                vid_resp = runway.generate_text_to_video(visual_prompt)

            if vid_resp.error:
                st.error(vid_resp.error)
            else:
                st.video(vid_resp.text)
                render_metrics(vid_resp)
