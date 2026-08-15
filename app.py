import re
import textwrap

import streamlit as st

from pipeline import run_research_pipeline


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="AI Research Lab",
    page_icon="§",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ============================================================
# MARKDOWN HELPER
# Streamlit renders a 4+ space indented block as a code block,
# so any multi-line HTML string built inside an indented Python
# block would otherwise show up as literal tags. This strips the
# shared leading whitespace before handing text to st.markdown.
# ============================================================

def md(text: str, **kwargs):
    st.markdown(textwrap.dedent(text), **kwargs)


# ============================================================
# SESSION STATE
# ============================================================

if "result" not in st.session_state:
    st.session_state.result = None
if "topic" not in st.session_state:
    st.session_state.topic = ""
if "history" not in st.session_state:
    st.session_state.history = []


# ============================================================
# STYLE
# ============================================================

md("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600;9..144,700&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500;600&display=swap');

:root {
    --bg: #0b0e12;
    --panel: #12161d;
    --border: #262c36;
    --text: #e9e6dd;
    --text-muted: #878c97;
    --accent: #c98a3a;
    --accent-soft: rgba(201, 138, 58, 0.14);
    --verify: #5b9483;
    --verify-soft: rgba(91, 148, 131, 0.14);
    --danger: #c0564f;
}

.stApp { background: var(--bg); color: var(--text); font-family: 'IBM Plex Sans', sans-serif; }
#MainMenu, footer, header { visibility: hidden; }
h1, h2, h3 { font-family: 'Fraunces', serif !important; letter-spacing: -0.01em; }
.main .block-container { max-width: 980px; padding-top: 2.5rem; padding-bottom: 4rem; }

.eyebrow {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12px;
    letter-spacing: 0.18em;
    color: var(--accent);
    text-transform: uppercase;
}
.subhead { color: var(--text-muted); font-size: 15px; max-width: 620px; line-height: 1.6; margin-top: 6px; }

div[data-testid="stTextInput"] input {
    background: var(--panel) !important;
    color: var(--text) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    min-height: 48px !important;
}
div[data-testid="stTextInput"] input:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 1px var(--accent) !important;
}
.stButton > button {
    min-height: 48px;
    border-radius: 8px;
    border: 1px solid var(--accent);
    background: var(--accent-soft);
    color: var(--accent);
    font-weight: 600;
    font-family: 'IBM Plex Mono', monospace;
    letter-spacing: 0.03em;
}
.stButton > button:hover { background: var(--accent); color: #14100a; }

.tracker { display: flex; gap: 10px; margin: 22px 0 6px 0; }
.tab-pill {
    flex: 1;
    border: 1px dashed var(--border);
    border-radius: 8px;
    padding: 10px 12px;
    font-family: 'IBM Plex Mono', monospace;
}
.tab-pill .num { font-size: 11px; color: var(--text-muted); letter-spacing: 0.1em; }
.tab-pill .label { font-size: 13px; font-weight: 600; margin-top: 2px; color: var(--text); }
.tab-pill.active { border: 1px solid var(--accent); background: var(--accent-soft); }
.tab-pill.active .num, .tab-pill.active .label { color: var(--accent); }
.tab-pill.done { border: 1px solid var(--verify); background: var(--verify-soft); }
.tab-pill.done .num, .tab-pill.done .label { color: var(--verify); }
.tab-pill.done .label::after { content: " \\2713"; }

.status-line { font-family: 'IBM Plex Mono', monospace; font-size: 13px; color: var(--text-muted); margin: 4px 0 18px 0; }

div[data-testid="stMetric"] { background: var(--panel); border: 1px solid var(--border); border-radius: 10px; padding: 14px 16px; }

.stTabs [data-baseweb="tab"] {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12px;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--text-muted);
}
.stTabs [aria-selected="true"] { color: var(--accent) !important; }

.stamp-wrap { display: flex; justify-content: center; margin: 6px 0 20px 0; }
.stamp {
    width: 112px; height: 112px;
    border-radius: 50%;
    border: 2px solid var(--tone, var(--accent));
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    transform: rotate(-7deg);
    font-family: 'IBM Plex Mono', monospace;
    color: var(--tone, var(--accent));
}
.stamp .score { font-size: 24px; font-weight: 700; line-height: 1; }
.stamp .tag { font-size: 9px; letter-spacing: 0.13em; margin-top: 4px; }

.footnote { display: flex; gap: 10px; padding: 10px 0; border-bottom: 1px solid var(--border); }
.footnote .n { font-family: 'IBM Plex Mono', monospace; color: var(--accent); font-size: 12px; min-width: 22px; }
.footnote a { color: var(--text); text-decoration: none; word-break: break-all; font-size: 13px; }
.footnote a:hover { color: var(--accent); }

.empty-wrap { text-align: center; padding: 70px 20px; color: var(--text-muted); }
.seal {
    width: 84px; height: 84px; border-radius: 50%;
    border: 1.5px dashed var(--border);
    display: flex; align-items: center; justify-content: center;
    margin: 0 auto 18px auto;
    font-family: 'IBM Plex Mono', monospace;
    color: var(--text-muted); font-size: 22px;
}
.empty-title { font-family: 'Fraunces', serif; font-size: 20px; color: var(--text); margin-bottom: 6px; }

.foot {
    text-align: center; color: var(--text-muted); font-size: 11px;
    font-family: 'IBM Plex Mono', monospace; letter-spacing: 0.08em;
    margin-top: 50px; padding-top: 18px; border-top: 1px solid var(--border);
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# CONSTANTS
# ============================================================

STAGES = [
    ("01", "Search", "search"),
    ("02", "Read", "reader"),
    ("03", "Write", "writer"),
    ("04", "Review", "critic"),
]

STAGE_PROGRESS = {
    ("search", "running"): 10, ("search", "complete"): 25,
    ("reader", "running"): 35, ("reader", "complete"): 50,
    ("writer", "running"): 65, ("writer", "complete"): 80,
    ("critic", "running"): 90, ("critic", "complete"): 100,
}


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:
    st.markdown("### Past Cases")
    if st.session_state.history:
        for item in reversed(st.session_state.history[-8:]):
            st.caption(f"· {item}")
    else:
        st.caption("Nothing filed yet.")


# ============================================================
# MASTHEAD
# ============================================================

md('<span class="eyebrow">● Automated Research Desk</span>', unsafe_allow_html=True)

st.title("AI Research Assistant")

md("""
<div class="subhead">
Enter a subject and agents will search, read, write, and review a
sourced report on it — end to end, without inventing facts along the way.
</div>
""", unsafe_allow_html=True)


# ============================================================
# INPUT
# ============================================================

md('<div class="eyebrow" style="margin-top:26px;">Open a new case</div>', unsafe_allow_html=True)

input_col, button_col = st.columns([5, 1])

with input_col:
    topic = st.text_input(
        "Research topic",
        value=st.session_state.topic,
        placeholder="e.g. Impact of generative AI on India's software job market",
        label_visibility="collapsed",
    )

with button_col:
    start = st.button("Begin Research", use_container_width=True)


# ============================================================
# PIPELINE TRACKER (idle by default, live during a run)
# ============================================================

tracker_ph = st.empty()
status_ph = st.empty()
progress_ph = st.empty()


def render_tracker(states: dict):
    pills = "".join(
        f'<div class="tab-pill {states.get(key, "idle")}">'
        f'<div class="num">{num}</div><div class="label">{label}</div></div>'
        for num, label, key in STAGES
    )
    tracker_ph.markdown(f'<div class="tracker">{pills}</div>', unsafe_allow_html=True)


render_tracker({})


# ============================================================
# RUN PIPELINE
# ============================================================

if start:

    cleaned_topic = topic.strip()

    if not cleaned_topic:
        st.warning("Enter a research topic first.")
    else:
        st.session_state.topic = cleaned_topic
        st.session_state.result = None
        states = {}

        def progress_callback(event):
            stage = event.get("stage", "")
            status = event.get("status", "running")
            message = event.get("message", "")

            states[stage] = "active" if status == "running" else "done"
            render_tracker(states)
            status_ph.markdown(f'<div class="status-line">› {message}</div>', unsafe_allow_html=True)
            progress_ph.progress(STAGE_PROGRESS.get((stage, status), 0))

        try:
            result = run_research_pipeline(topic=cleaned_topic, progress_callback=progress_callback)
            st.session_state.result = result

            if cleaned_topic not in st.session_state.history:
                st.session_state.history.append(cleaned_topic)

            status_ph.markdown(
                '<div class="status-line" style="color:var(--verify);">✓ Case complete — report ready below.</div>',
                unsafe_allow_html=True,
            )

        except Exception as error:
            status_ph.markdown(
                '<div class="status-line" style="color:var(--danger);">✗ The pipeline hit an error.</div>',
                unsafe_allow_html=True,
            )
            st.error("Something went wrong while running the agents.")
            st.exception(error)


# ============================================================
# HELPERS
# ============================================================

def extract_urls(text: str) -> list:
    if not text:
        return []
    urls = re.findall(r"https?://[^\s)\]}>\"']+", text)
    cleaned = []
    for url in urls:
        url = url.rstrip(".,;")
        if url not in cleaned:
            cleaned.append(url)
    return cleaned


def extract_score(feedback: str):
    if not feedback:
        return None
    match = re.search(r"Score\s*:\s*(\d+(?:\.\d+)?)\s*/\s*10", feedback, re.IGNORECASE)
    return float(match.group(1)) if match else None


# ============================================================
# RESULTS
# ============================================================

result = st.session_state.result

if result:

    st.divider()

    report = result.get("report", "")
    feedback = result.get("feedback", "")
    search_result = result.get("search_result", "")
    scraped_content = result.get("scraped_content", "")

    score = extract_score(feedback)
    score_display = f"{score:g}/10" if score is not None else "N/A"
    urls = extract_urls(search_result + "\n" + scraped_content + "\n" + report)

    m1, m2, m3 = st.columns(3)
    with m1:
        st.metric("Status", "Complete")
    with m2:
        st.metric("Critic Score", score_display)
    with m3:
        st.metric("Sources", len(urls))

    report_tab, critic_tab, log_tab, sources_tab = st.tabs(
        ["Report", "Review", "Research Log", "Sources"]
    )

    with report_tab:
        if report:
            with st.container(border=True):
                st.markdown(report)
            st.download_button(
                "Download report (.md)",
                data=report,
                file_name="research_report.md",
                mime="text/markdown",
                use_container_width=True,
            )
        else:
            st.info("No report was generated.")

    with critic_tab:
        if feedback:
            if score is not None and score >= 8:
                tone = "var(--verify)"
            elif score is not None and score >= 5:
                tone = "var(--accent)"
            elif score is not None:
                tone = "var(--danger)"
            else:
                tone = "var(--text-muted)"

            stamp_html = (
                f'<div class="stamp-wrap"><div class="stamp" style="--tone:{tone};">'
                f'<div class="score">{score_display}</div>'
                f'<div class="tag">Peer Reviewed</div></div></div>'
            )
            st.markdown(stamp_html, unsafe_allow_html=True)

            with st.container(border=True):
                st.markdown(feedback)
        else:
            st.info("No review available.")

    with log_tab:
        search_sub, scrape_sub = st.tabs(["Search Results", "Scraped Source"])
        with search_sub:
            if search_result:
                with st.container(border=True):
                    st.markdown(search_result)
            else:
                st.info("No search output captured.")
        with scrape_sub:
            if scraped_content:
                with st.container(border=True):
                    st.markdown(scraped_content)
            else:
                st.info("No source was scraped.")

    with sources_tab:
        if urls:
            rows = "".join(
                f'<div class="footnote"><span class="n">{i:02d}</span>'
                f'<a href="{u}" target="_blank">{u}</a></div>'
                for i, u in enumerate(urls, start=1)
            )
            st.markdown(rows, unsafe_allow_html=True)
        else:
            st.info("No sources were detected in the output.")

else:
    st.divider()
    md("""
    <div class="empty-wrap">
        <div class="seal">§</div>
        <div class="empty-title">No case open yet</div>
        <div>Enter a subject above and choose "Begin Research" to start the file.</div>
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# FOOTER
# ============================================================

md("""
<div class="foot">AI Research Lab</div>
""", unsafe_allow_html=True)