import html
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
:root {
    --bg: #0a0d14;
    --panel: rgba(255,255,255,0.035);
    --border: rgba(148,163,184,0.18);
    --text: #e6e9f2;
    --muted: #94a3b8;
    --accent: #8b5cf6;
    --accent2: #22d3ee;
}
.stApp {
    background:
        radial-gradient(900px 500px at 85% -10%, rgba(139,92,246,0.16), transparent 60%),
        radial-gradient(700px 450px at 10% 0%, rgba(34,211,238,0.10), transparent 60%),
        var(--bg);
    color: var(--text);
}
header[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 2.6rem; padding-bottom: 2rem; max-width: 1400px; }
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp p, .stApp li,
.stApp label, .stApp [data-testid="stWidgetLabel"] { color: var(--text); }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p { color: var(--muted); }

/* Sidebar */
section[data-testid="stSidebar"] {
    background: rgba(15,19,30,0.96);
    border-right: 1px solid var(--border);
}

/* Inputs */
.stTextArea textarea, [data-baseweb="select"] > div, [data-baseweb="textarea"],
[data-baseweb="base-input"], [data-testid="stFileUploaderDropzone"],
[data-testid="stSelectbox"] [role="group"] {
    background-color: #121726 !important;
    color: var(--text) !important;
    border-color: var(--border) !important;
    border-radius: 10px !important;
}
.stTextArea textarea::placeholder { color: #64748b !important; }
[data-testid="stSelectbox"] input, [data-testid="stSelectbox"] svg,
[data-baseweb="select"] * { color: var(--text) !important; }
[data-baseweb="popover"] > div, [data-baseweb="menu"], ul[role="listbox"],
[data-testid="stSelectboxVirtualDropdown"], [role="listbox"] {
    background-color: #121726 !important;
}
[role="option"], [role="option"] * { color: var(--text) !important; }
[data-testid="stFileUploaderDropzone"] * { color: var(--muted) !important; }

/* Buttons */
.stButton > button, [data-testid="stFileUploaderDropzone"] button {
    background: var(--panel);
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 10px;
    font-weight: 600;
}
.stButton > button:hover { border-color: var(--accent); color: #fff; }
.stButton > button[kind="primary"] {
    background: linear-gradient(90deg, #7c3aed, #2563eb);
    border: 0;
    color: #fff;
    box-shadow: 0 6px 22px rgba(124,58,237,0.35);
}
.stButton > button[kind="primary"] p { color: #fff; }

/* Tabs */
[data-testid="stTabs"] [role="tab"] p { color: var(--muted); font-weight: 600; }
[data-testid="stTabs"] [role="tab"][aria-selected="true"] p { color: #fff; }

/* Glass cards (bordered containers) and expanders */
[class*="st-key-card_"], [data-testid="stExpander"] details {
    background: var(--panel);
    border: 1px solid var(--border) !important;
    border-radius: 16px !important;
    backdrop-filter: blur(12px);
}
[data-testid="stExpander"] summary:hover { background: rgba(255,255,255,0.04); }
pre, code { background-color: #111827 !important; }

/* Hero */
.hero {
    padding: 1.1rem 1.5rem;
    margin-bottom: 0.8rem;
    border-radius: 18px;
    border: 1px solid var(--border);
    background: linear-gradient(120deg, rgba(124,58,237,0.30), rgba(37,99,235,0.18) 50%, rgba(34,211,238,0.14));
}
.hero h1 {
    margin: 0; padding: 0; font-size: 1.9rem; font-weight: 800;
    background: linear-gradient(90deg, #c4b5fd, #93c5fd, #67e8f9);
    -webkit-background-clip: text; background-clip: text;
    -webkit-text-fill-color: transparent;
}
.hero p { margin: 0.2rem 0 0; color: var(--muted); }

/* Badges */
.badge {
    display: inline-block; padding: 2px 10px; border-radius: 999px;
    font-size: 0.72rem; font-weight: 700; border: 1px solid; white-space: nowrap;
}
.badge.ok   { color: #4ade80; border-color: rgba(74,222,128,0.4); background: rgba(74,222,128,0.10); }
.badge.off  { color: #94a3b8; border-color: var(--border); background: rgba(148,163,184,0.08); }
.badge.fast { color: #67e8f9; border-color: rgba(103,232,249,0.45); background: rgba(34,211,238,0.12); }
.badge.cheap{ color: #86efac; border-color: rgba(134,239,172,0.45); background: rgba(74,222,128,0.12); }
.badge.win  { color: #fde68a; border-color: rgba(253,230,138,0.5); background: rgba(250,204,21,0.14); }
.badge.warn { color: #fdba74; border-color: rgba(253,186,116,0.45); background: rgba(249,115,22,0.12); }
.badge.err  { color: #fca5a5; border-color: rgba(252,165,165,0.45); background: rgba(239,68,68,0.12); }
.status-row {
    display: flex; justify-content: space-between; align-items: center; gap: 8px;
    padding: 7px 10px; margin-bottom: 6px; border-radius: 10px;
    border: 1px solid var(--border); background: var(--panel); font-size: 0.86rem;
}

.status-row > span:first-child { color: var(--text); }
[data-testid="stToast"] { background: #1a2033 !important; border: 1px solid var(--border); }
[data-testid="stToast"] * { color: var(--text) !important; }

/* Metric pills */
.metrics { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; margin: 0.4rem 0 0.6rem; }
.metric {
    padding: 8px; border-radius: 12px;
    border: 1px solid var(--border); background: var(--panel);
}
.metric span { display: block; font-size: 0.68rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.05em; }
.metric b { display: block; font-size: 0.9rem; color: var(--text); overflow-wrap: anywhere; }

/* Compare card header: fixed height keeps the three columns aligned */
.cmp-head { height: 92px; overflow: hidden; }
.cmp-head .prov { font-size: 1.05rem; font-weight: 700; }
.cmp-head .model { font-size: 0.8rem; color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.cmp-head .badges { display: flex; gap: 6px; flex-wrap: wrap; margin-top: 6px; }

/* Fallback banner */
.fallback {
    padding: 10px 14px; margin-bottom: 0.7rem; border-radius: 12px;
    border: 1px solid rgba(253,186,116,0.45); background: rgba(249,115,22,0.12); color: #fed7aa;
}
.empty {
    padding: 2.5rem 1rem; text-align: center; color: var(--muted);
    border: 1px dashed var(--border); border-radius: 16px;
}
</style>
"""

def badge(label: str, kind: str) -> str:
    return f'<span class="badge {kind}">{html.escape(label)}</span>'

def render_metrics(res):
    items = [
        ("Latency", f"{res.latency_ms} ms"),
        ("Tokens / Units", res.tokens_or_units),
        ("Est. Cost", f"${res.estimated_cost_usd:.6f}"),
    ]
    cells = "".join(f'<div class="metric"><span>{k}</span><b>{html.escape(str(v))}</b></div>' for k, v in items)
    st.markdown(f'<div class="metrics">{cells}</div>', unsafe_allow_html=True)

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
st.markdown(
    '<div class="hero"><h1>PolyGen: One Portal, Every Model</h1>'
    '<p>Multi-provider AI portal: run, compare and track text, audio, image and video models.</p></div>',
    unsafe_allow_html=True,
)

if "history" not in st.session_state:
    st.session_state.history = []

PROVIDERS = get_providers()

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
        f'<div class="status-row"><span>{html.escape(p.name)}</span>'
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
            with st.spinner(f"Running on {sel_prov.name} / {sel_model}..."):
                res = run_with_fallback(sel_prov.name, task, sel_model, prompt, uploaded)
            st.session_state.last_run = (run_key, res)
            if not res.error:
                if res.fallback_used:
                    st.toast(f"Fell back to {res.provider} ({res.model})", icon="⚠️")
                st.session_state.history.insert(0, {"modality": modality, "task": task, "provider": res.provider, "model": res.model, "prompt": prompt, "output": res.text})

        last = st.session_state.get("last_run")
        if not last or last[0] != run_key:
            st.markdown('<div class="empty">Your output and run metrics will appear here.</div>', unsafe_allow_html=True)
        else:
            res = last[1]
            if res.error:
                st.error(res.error)
            else:
                if res.fallback_used:
                    st.markdown(
                        f'<div class="fallback">⚠️ <b>Automatic fallback.</b> Primary model failed, so this answer came from '
                        f'{html.escape(str(res.provider))} ({html.escape(str(res.model))}).</div>',
                        unsafe_allow_html=True,
                    )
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
                    with st.spinner("Summarising..."):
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
            with st.spinner("Running all 3 models..."):
                with ThreadPoolExecutor(max_workers=3) as ex:
                    futures = [ex.submit(run_with_fallback, p, "Chat", m, cmp_prompt) for p, m in picks]
                    results = [f.result() for f in futures]

            # Badges rank successful runs only, and need at least two to compare.
            ok = [r for r in results if not r.error]
            best_ms = min((r.latency_ms for r in ok), default=None) if len(ok) > 1 else None
            best_cost = min((r.estimated_cost_usd for r in ok), default=None) if len(ok) > 1 else None

            out_cols = st.columns(3)
            for i, (col, res) in enumerate(zip(out_cols, results)):
                with col, st.container(border=True, key=f"card_cmp{i}"):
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
                        if res.error:
                            st.error(res.error)
                        else:
                            st.write(res.text)
                    if not res.error:
                        render_metrics(res)
            if len(ok) > 1:
                st.caption("Badges compare speed and estimated cost only, not answer quality. 🏆 means fastest and cheapest.")

with tab3:
    if not st.session_state.history:
        st.markdown('<div class="empty">No runs yet. Successful Single Run results are listed here.</div>', unsafe_allow_html=True)
    for h in st.session_state.history:
        with st.expander(f"[{h['modality']} / {h['task']}] {h['provider']} — {h['model']}"):
            st.markdown(f"**Prompt:** {h['prompt']}")
            st.markdown(f"**Output:** {h['output']}")