import streamlit as st
from concurrent.futures import ThreadPoolExecutor
from dotenv import load_dotenv
from providers.registry import get_providers

load_dotenv(override=True)
st.set_page_config(page_title="PolyGen — One Portal, Every Model", layout="wide")
st.title("PolyGen: One Portal, Every Model")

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

tab1, tab2, tab3 = st.tabs(["Single Run", "Compare Mode (3+ Models)", "History"])

with tab1:
    uploaded = None
    if modality in ("Audio", "Image", "Video") and task in ("Speech to text", "Image understanding", "Video summarising"):
        uploaded = st.file_uploader(f"Upload {modality.lower()} file")
    prompt = st.text_area("Prompt", placeholder=f"Enter your {task} prompt...")
    if st.button("Run", type="primary"):
        with st.spinner(f"Running on {sel_prov.name} / {sel_model}..."):
            res = run_with_fallback(sel_prov.name, task, sel_model, prompt, uploaded)
        if res.error:
            st.error(res.error)
        else:
            if res.fallback_used:
                st.warning(f"Primary model failed; automatically fell back to {res.provider} ({res.model}).")
            if res.text:
                st.markdown(res.text)
            if res.media_bytes:
                if modality == "Audio":
                    st.audio(res.media_bytes, format="audio/mp3")
                elif modality == "Image":
                    st.image(res.media_bytes)
            c1, c2, c3 = st.columns(3)
            c1.metric("Latency", f"{res.latency_ms} ms")
            c2.metric("Tokens / Units", res.tokens_or_units)
            c3.metric("Est. Cost", f"${res.estimated_cost_usd:.6f}")
            st.session_state.history.insert(0, {"modality": modality, "task": task, "provider": res.provider, "model": res.model, "prompt": prompt, "output": res.text})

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
            with cols_cfg[i]:
                default_idx = min(i, len(configured_text) - 1)
                p = st.selectbox(f"Model {i+1} Provider", [x.name for x in configured_text], index=default_idx, key=f"cp{i}")
                m_list = PROVIDERS[p].list_models("Chat")
                m = st.selectbox(f"Model {i+1}", m_list, key=f"cm{i}")
                picks.append((p, m))
        if st.button("Compare All 3"):
            with ThreadPoolExecutor(max_workers=3) as ex:
                futures = [ex.submit(run_with_fallback, p, "Chat", m, cmp_prompt) for p, m in picks]
                results = [f.result() for f in futures]
            out_cols = st.columns(3)
            for col, res in zip(out_cols, results):
                with col:
                    st.subheader(f"{res.provider} / {res.model}")
                    if res.error:
                        st.error(res.error)
                    else:
                        st.write(res.text)
                        st.caption(f"⏱ {res.latency_ms} ms | 🔢 {res.tokens_or_units} tokens | 💲 ${res.estimated_cost_usd:.6f}")

with tab3:
    for h in st.session_state.history:
        with st.expander(f"[{h['modality']} / {h['task']}] {h['provider']} — {h['model']}"):
            st.markdown(f"**Prompt:** {h['prompt']}")
            st.markdown(f"**Output:** {h['output']}")
