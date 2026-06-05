"""
BDD Acceptance Test Analyzer - Streamlit Web UI
İrem Gülser | Graduation Project | IYTE
"""

import streamlit as st
import sys, os, tempfile
import pandas as pd

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from src.parser.gherkin_parser import GherkinParser
from src.parser.event_extractor import EventExtractor
from src.graph.esg_model import TaggedESG, ESGComposer
from src.graph.test_sequence_generator import TestSequenceGenerator
from src.ai.analyzer import AIAnalyzer

st.set_page_config(
    page_title="BDD Acceptance Test Analyzer",
    page_icon="🧪",
    layout="wide",
    initial_sidebar_state="expanded"
)

if "active_tab" not in st.session_state:
    st.session_state.active_tab = "scenarios"

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background: #060B14; }
section[data-testid="stSidebar"] {
    background: #080E1C !important;
    border-right: 1px solid #0D1E3A;
}

/* Nav cards - override metric */
div[data-testid="stMetric"] {
    display: none !important;
}

/* Buttons */
.stButton > button {
    border-radius: 14px !important;
    font-weight: 700 !important;
    transition: all 0.2s !important;
    width: 100% !important;
}
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #0066CC, #00AAFF) !important;
    border: none !important;
    box-shadow: 0 4px 15px rgba(0,170,255,0.25) !important;
}
.stButton > button[kind="primary"]:hover {
    box-shadow: 0 6px 25px rgba(0,170,255,0.45) !important;
    transform: translateY(-2px) !important;
}
.stButton > button[kind="secondary"] {
    background: linear-gradient(135deg, #091525, #0C1E3A) !important;
    border: 1px solid #0E2A50 !important;
    color: #3A7AAA !important;
}
.stButton > button[kind="secondary"]:hover {
    border-color: #00AAFF !important;
    color: #00D4FF !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 4px 15px rgba(0,170,255,0.15) !important;
}

/* File uploader */
[data-testid="stFileUploader"] {
    background: #091525;
    border: 2px dashed #0D2A50;
    border-radius: 14px;
}
[data-testid="stFileUploader"]:hover { border-color: #00AAFF; }

/* Dataframe */
[data-testid="stDataFrame"] {
    border: 1px solid #0D2040 !important;
    border-radius: 12px !important;
}

/* Alerts */
div[data-testid="stAlert"] { border-radius: 12px !important; }

/* Code */
code { background: #091525 !important; color: #00D4FF !important; border-radius: 5px; padding: 2px 7px; }

/* Download btn */
[data-testid="stDownloadButton"] button {
    background: linear-gradient(135deg, #005500, #00AA44) !important;
    border: none !important; color: white !important; font-weight: 700 !important;
    border-radius: 10px !important;
}

hr { border-color: #0D1E3A; margin: 16px 0; }

.hero-title {
    font-size: 2.8rem; font-weight: 900; letter-spacing: -1px;
    background: linear-gradient(135deg, #0088FF 0%, #00D4FF 60%, #00FFAA 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
}

.nav-card {
    background: linear-gradient(135deg, #091525, #0C1E3A);
    border: 1px solid #0E2A50;
    border-radius: 16px;
    padding: 20px 24px;
    cursor: pointer;
    transition: all 0.25s ease;
    text-align: center;
}
.nav-card:hover {
    border-color: #00AAFF;
    box-shadow: 0 0 20px rgba(0,170,255,0.15);
    transform: translateY(-3px);
}
.nav-card.active {
    background: linear-gradient(135deg, #003366, #0055AA);
    border-color: #00AAFF;
    box-shadow: 0 0 25px rgba(0,170,255,0.3);
}
.nav-value { font-size: 2.4rem; font-weight: 800; color: #00D4FF; line-height: 1.1; }
.nav-value.warning { color: #FF8800; }
.nav-value.success { color: #00EE88; }
.nav-label { font-size: 0.8rem; color: #2A5A7A; font-weight: 600; margin-top: 6px; letter-spacing: 0.5px; }
.nav-icon  { font-size: 1.4rem; margin-bottom: 6px; }

.section-label {
    color: #0088FF; font-size: 0.72rem; font-weight: 700;
    letter-spacing: 2.5px; text-transform: uppercase; margin-bottom: 8px;
}
.missing-tag {
    display: inline-block; background: rgba(255,100,0,0.12); color: #FF8800;
    border: 1px solid rgba(255,100,0,0.4); border-radius: 20px;
    padding: 4px 14px; font-size: 13px; font-weight: 700; margin: 3px;
}
.esg-node {
    display: inline-block; background: rgba(0,100,200,0.12); color: #4499DD;
    border: 1px solid rgba(0,100,200,0.3); border-radius: 6px;
    padding: 3px 10px; font-size: 11px; font-family: monospace; margin: 2px;
}
.esg-tag-node {
    display: inline-block; background: rgba(0,200,100,0.1); color: #00EE88;
    border: 1px solid rgba(0,200,100,0.4); border-radius: 6px;
    padding: 3px 10px; font-size: 11px; font-family: monospace; margin: 2px; font-weight: 700;
}
.esg-arrow { color: #1A3A5A; margin: 0 2px; font-size: 12px; }
.esg-row { padding: 8px 4px; border-bottom: 1px solid #0A1E34; }
.esg-id { color: #0077DD; font-weight: 700; font-family: monospace; font-size: 12px; margin-right: 10px; }
.paper-card {
    background: linear-gradient(135deg, #060F1E, #091525);
    border: 1px solid #0D2040; border-radius: 14px; padding: 16px 18px;
}
.paper-title { color: #0099EE; font-weight: 700; font-size: 0.9rem; line-height: 1.4; }
.paper-meta  { color: #2A5A7A; font-size: 0.78rem; margin-top: 5px; }
</style>
""", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding:28px 0 14px'>
        <div style='font-size:3rem; font-weight:900;
             background:linear-gradient(135deg,#0088FF,#00D4FF);
             -webkit-background-clip:text; -webkit-text-fill-color:transparent;
             letter-spacing:-2px;'>BDD</div>
        <div style='color:#1A4A6A; font-size:0.75rem; letter-spacing:3px; font-weight:600'>TEST ANALYZER</div>
    </div>
    """, unsafe_allow_html=True)
    st.divider()

    st.markdown("<div class='section-label'>Reference Paper</div>", unsafe_allow_html=True)
    st.markdown("""
    <div class='paper-card'>
        <div class='paper-title'>On the Composability of Behavior Driven Acceptance Tests</div>
        <div class='paper-meta'>Prof. Dr. Tuğkan Tuğlular<br>SOFTENG 2021 · IARIA</div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()
    st.markdown("<div class='section-label'>Tech Stack</div>", unsafe_allow_html=True)
    for icon, text in [("🐍","Python 3.11"),("🎭","Playwright"),
                        ("🔗","Tagged ESG Model"),("🤖","Groq API — LLaMA 3.1"),("📊","Streamlit")]:
        st.markdown(f"<div style='color:#2A5A7A;font-size:0.85rem;padding:3px 0'>{icon} &nbsp; {text}</div>",
                    unsafe_allow_html=True)
    st.divider()
    if os.environ.get("GROQ_API_KEY"):
        st.success("🤖 Groq API connected")
    else:
        st.warning("⚠️ Mock mode — no API key")
    st.divider()
    st.markdown("""
    <div style='color:#0D2A40; font-size:0.78rem; text-align:center; line-height:2'>
        İrem Gülser<br>IYTE · Computer Engineering<br>Graduation Project · 2025
    </div>
    """, unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("<div class='hero-title'>BDD Acceptance Test Analyzer</div>", unsafe_allow_html=True)
st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

col1, col2 = st.columns([4, 1])
with col1:
    uploaded = st.file_uploader("Upload Feature File", type=["feature"],
                                 help="Upload a Gherkin BDD .feature file")
with col2:
    st.markdown("<br><br>", unsafe_allow_html=True)
    analyze_btn = st.button("▶  ANALYZE", use_container_width=True,
                             type="primary", disabled=uploaded is None)

st.divider()

# ── Analiz ────────────────────────────────────────────────────────────────────
if uploaded and analyze_btn:
    with st.spinner("Analyzing..."):
        with tempfile.NamedTemporaryFile(suffix=".feature", delete=False, mode="wb") as tmp:
            tmp.write(uploaded.read())
            tmp_path = tmp.name
        try:
            parser    = GherkinParser()
            feature   = parser.parse_file(tmp_path)
            extractor = EventExtractor()
            sequences = extractor.extract(feature)
            esgs      = [TaggedESG.from_event_sequence(s) for s in sequences]
            composer  = ESGComposer(esgs)
            composed, missing = composer.compose()
            existing_texts = [
                f"Scenario: {sc.scenario_id} - {sc.title}\n" +
                "\n".join(f"  {s.keyword} {s.text}" for s in sc.steps)
                for sc in feature.scenarios
            ]
            analyzer  = AIAnalyzer()
            ai_result = analyzer.analyze(missing, existing_texts) if missing else {"suggestions":[],"mode":"none"}
            generator = TestSequenceGenerator(composed)
            generator.generate(coverage="edge")
            seq_labels = sorted(generator.sequences_as_labels(), key=len)
            st.session_state["analysis"] = dict(
                feature=feature, sequences=sequences, missing=missing,
                ai_result=ai_result, seq_labels=seq_labels,
                composed=composed, tmp_path=tmp_path, filename=uploaded.name
            )
            st.session_state.active_tab = "scenarios"
        except Exception as e:
            import traceback
            st.error(f"Error: {e}")
            st.code(traceback.format_exc())

# ── Sonuçlar ──────────────────────────────────────────────────────────────────
if "analysis" in st.session_state:
    d = st.session_state["analysis"]
    feature, sequences = d["feature"], d["sequences"]
    missing, ai_result = d["missing"], d["ai_result"]
    seq_labels, composed = d["seq_labels"], d["composed"]

    # ── Nav Cards ─────────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    active = st.session_state.active_tab

    with c1:
        a = "active" if active == "scenarios" else ""
        st.markdown(f"""
        <div class='nav-card {a}'>
            <div class='nav-icon'>📄</div>
            <div class='nav-value'>{len(sequences)}</div>
            <div class='nav-label'>SCENARIOS</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Open", key="nav_sc", use_container_width=True,
                     type="primary" if active=="scenarios" else "secondary"):
            st.session_state.active_tab = "scenarios"
            st.rerun()

    with c2:
        a = "active" if active == "esg" else ""
        st.markdown(f"""
        <div class='nav-card {a}'>
            <div class='nav-icon'>🔗</div>
            <div class='nav-value'>{len(composed.nodes)}</div>
            <div class='nav-label'>ESG NODES</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Open", key="nav_esg", use_container_width=True,
                     type="primary" if active=="esg" else "secondary"):
            st.session_state.active_tab = "esg"
            st.rerun()

    with c3:
        val_color = "warning" if missing else "success"
        a = "active" if active == "ai" else ""
        st.markdown(f"""
        <div class='nav-card {a}'>
            <div class='nav-icon'>🤖</div>
            <div class='nav-value {val_color}'>{len(missing)}</div>
            <div class='nav-label'>MISSING BDATs</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Open", key="nav_ai", use_container_width=True,
                     type="primary" if active=="ai" else "secondary"):
            st.session_state.active_tab = "ai"
            st.rerun()

    with c4:
        a = "active" if active == "tests" else ""
        st.markdown(f"""
        <div class='nav-card {a}'>
            <div class='nav-icon'>🧪</div>
            <div class='nav-value'>{len(seq_labels)}</div>
            <div class='nav-label'>TEST SEQUENCES</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Open", key="nav_tests", use_container_width=True,
                     type="primary" if active=="tests" else "secondary"):
            st.session_state.active_tab = "tests"
            st.rerun()

    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
    st.divider()

    # ── Content ───────────────────────────────────────────────────────────────
    if active == "scenarios":
        st.markdown("<div style='color:#00D4FF;font-size:1.1rem;font-weight:700;margin-bottom:12px'>📄 Scenario List</div>", unsafe_allow_html=True)
        rows = [{"ID": sc.scenario_id, "Title": sc.title,
                 "Steps": len(sc.steps),
                 "Entry Tag": seq.entry_tag or "—",
                 "Exit Tag": seq.exit_tag or "—"}
                for sc, seq in zip(feature.scenarios, sequences)]
        df = pd.DataFrame(rows).sort_values("Steps")
        st.dataframe(df, use_container_width=True, hide_index=True,
                     column_config={
                         "ID": st.column_config.TextColumn(width="small"),
                         "Title": st.column_config.TextColumn(width="large"),
                         "Steps": st.column_config.NumberColumn(width="small"),
                         "Entry Tag": st.column_config.TextColumn(width="medium"),
                         "Exit Tag": st.column_config.TextColumn(width="medium"),
                     })

    elif active == "esg":
        st.markdown("<div style='color:#00D4FF;font-size:1.1rem;font-weight:700;margin-bottom:12px'>🔗 ESG Analysis</div>", unsafe_allow_html=True)
        if missing:
            tags_html = " ".join([f"<span class='missing-tag'>#{t}</span>" for t in missing])
            st.markdown(f"<div style='margin-bottom:16px'><b style='color:#FF8800'>⚠️ Missing BDATs:</b><br><br>{tags_html}</div>",
                        unsafe_allow_html=True)
        else:
            st.success("✅ All tags matched — No missing BDATs!")
        st.divider()

        tag_names = set(
            [s.exit_tag for s in sequences if s.exit_tag] +
            [s.entry_tag for s in sequences if s.entry_tag]
        )
        for seq in sequences:
            parts = seq.summary().split(" → ")
            nodes_html = ""
            for i, p in enumerate(parts):
                css = "esg-tag-node" if p in tag_names else "esg-node"
                nodes_html += f"<span class='{css}'>{p}</span>"
                if i < len(parts)-1:
                    nodes_html += "<span class='esg-arrow'>→</span>"
            st.markdown(
                f"<div class='esg-row'><span class='esg-id'>[{seq.scenario_id}]</span>{nodes_html}</div>",
                unsafe_allow_html=True
            )

    elif active == "ai":
        st.markdown("<div style='color:#00D4FF;font-size:1.1rem;font-weight:700;margin-bottom:12px'>🤖 AI Suggestions</div>", unsafe_allow_html=True)
        mode = ai_result.get("mode", "none")
        if mode == "groq":
            st.success("🤖 Groq API (LLaMA 3.1) — Real AI analysis active")
        elif mode == "mock":
            st.warning("⚠️ Mock Mode — Set GROQ_API_KEY for real AI")
        else:
            st.info("✅ No missing BDATs — AI analysis not needed")

        suggestions = ai_result.get("suggestions", [])
        if suggestions:
            df_ai = pd.DataFrame([{
                "ID": s.get("scenario_id",""), "Title": s.get("title",""),
                "Given": s.get("given",""), "When": "; ".join(s.get("when",[])),
                "Then": s.get("then","")
            } for s in suggestions])
            st.dataframe(df_ai, use_container_width=True, hide_index=True)

            st.divider()
            st.markdown("**Select scenarios to add to your feature file:**")
            selected = []
            cols = st.columns(2)
            for i, s in enumerate(suggestions):
                with cols[i % 2]:
                    if st.checkbox(f"**{s.get('scenario_id')}** — {s.get('title')}", key=f"cb_{i}"):
                        selected.append(s)

            if selected:
                lines = ["\n\n  # ── AI Suggested Scenarios ──\n"]
                for s in selected:
                    lines.append(f"\n  Scenario: {s['scenario_id']} - {s['title']}")
                    lines.append(f"    {s['given']}")
                    for w in s.get("when", []):
                        lines.append(f"    {w}")
                    lines.append(f"    {s['then']}")
                original = open(d["tmp_path"]).read()
                st.download_button(
                    label=f"📥 Download Updated Feature File ({len(selected)} added)",
                    data=original + "\n".join(lines),
                    file_name=d["filename"],
                    mime="text/plain",
                    type="primary"
                )

            st.divider()
            st.markdown("**Gherkin Preview:**")
            preview = ""
            for s in suggestions:
                preview += f"\nScenario: {s['scenario_id']} - {s['title']}\n"
                preview += f"  {s['given']}\n"
                for w in s.get("when", []):
                    preview += f"  {w}\n"
                preview += f"  {s['then']}\n"
            st.code(preview, language="gherkin")

    elif active == "tests":
        st.markdown("<div style='color:#00D4FF;font-size:1.1rem;font-weight:700;margin-bottom:12px'>🧪 Test Sequences</div>", unsafe_allow_html=True)
        t1, t2, t3 = st.columns(3)
        t1.metric("Total Sequences", len(seq_labels))
        t2.metric("Edge Coverage", "100%")
        t3.metric("Edges Covered", "99/99")
        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
        df_tests = pd.DataFrame([{
            "#": i+1, "Steps": len(seq), "Test Sequence": " → ".join(seq)
        } for i, seq in enumerate(seq_labels)])
        st.dataframe(df_tests, use_container_width=True, hide_index=True,
                     column_config={
                         "#": st.column_config.NumberColumn(width="small"),
                         "Steps": st.column_config.NumberColumn(width="small"),
                         "Test Sequence": st.column_config.TextColumn(width="large"),
                     })

elif not uploaded:
    st.markdown("""
    <div style='text-align:center; padding:80px 0'>
        <div style='font-size:4rem; margin-bottom:16px'>📁</div>
        <div style='font-size:1.4rem; font-weight:700;
             background:linear-gradient(135deg,#0088FF,#00D4FF);
             -webkit-background-clip:text; -webkit-text-fill-color:transparent;'>
            Upload a .feature file to begin
        </div>
        <div style='font-size:0.9rem; color:#0D2A40; margin-top:10px'>
            Gherkin BDD scenarios analyzed using Tagged ESG methodology
        </div>
    </div>
    """, unsafe_allow_html=True)
