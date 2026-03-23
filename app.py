"""
Feature Flow Intelligence System
Main entry point - Run with: streamlit run app.py
"""

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="AI Workflow Intelligence Engine",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Inter:wght@300;400;600;700&display=swap');

:root {
    --bg: #0d1117; --bg2: #161b22; --bg3: #21262d;
    --accent: #00e5ff; --accent2: #7c3aed; --accent3: #10b981;
    --text: #e6edf3; --text2: #8b949e; --border: #30363d;
    --danger: #f85149; --warn: #f0883e;
}

html, body, [class*="css"] {
    background-color: var(--bg) !important;
    color: var(--text) !important;
    font-family: 'Inter', sans-serif !important;
}
.main { background-color: var(--bg) !important; }
[data-testid="stSidebarNav"] { display: none !important; }

[data-testid="stSidebar"] {
    background: #13161d !important;
    border-right: 1px solid #30363d !important;
}

/* ═══════════════════════════════════════════════
   3D ANIMATED NAV BUTTONS
   ═══════════════════════════════════════════════ */
[data-testid="stSidebar"] .stButton > button {
    position: relative !important;
    display: flex !important;
    align-items: center !important;
    width: 100% !important;
    background: linear-gradient(145deg, #1e2330, #161b22) !important;
    border: 1px solid #2a2f3e !important;
    border-bottom: 3px solid #0a0d12 !important;
    border-radius: 10px !important;
    color: #8b949e !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 13.5px !important;
    font-weight: 500 !important;
    padding: 11px 16px !important;
    margin: 4px 0 !important;
    text-align: left !important;
    justify-content: flex-start !important;
    cursor: pointer !important;
    transition:
        transform 0.12s ease,
        box-shadow 0.12s ease,
        background 0.2s ease,
        color 0.2s ease,
        border-color 0.2s ease !important;
    box-shadow:
        0 4px 8px rgba(0,0,0,0.4),
        0 1px 0 rgba(255,255,255,0.04) inset !important;
    transform: perspective(600px) rotateX(0deg) translateY(0px) !important;
    letter-spacing: 0.2px !important;
    overflow: hidden !important;
}

/* Shimmer sweep on hover */
[data-testid="stSidebar"] .stButton > button::before {
    content: '' !important;
    position: absolute !important;
    top: 0 !important; left: -100% !important;
    width: 60% !important; height: 100% !important;
    background: linear-gradient(
        90deg,
        transparent,
        rgba(0,229,255,0.06),
        transparent
    ) !important;
    transition: left 0.4s ease !important;
    pointer-events: none !important;
}

[data-testid="stSidebar"] .stButton > button:hover::before {
    left: 160% !important;
}

/* 3D press + glow on hover */
[data-testid="stSidebar"] .stButton > button:hover {
    background: linear-gradient(145deg, #1e2d3d, #162030) !important;
    border-color: rgba(0,229,255,0.35) !important;
    border-bottom-color: rgba(0,229,255,0.15) !important;
    color: #00e5ff !important;
    transform: perspective(600px) rotateX(2deg) translateY(-2px) !important;
    box-shadow:
        0 8px 20px rgba(0,229,255,0.15),
        0 2px 4px rgba(0,0,0,0.5),
        0 1px 0 rgba(0,229,255,0.1) inset !important;
}

/* 3D click press down */
[data-testid="stSidebar"] .stButton > button:active {
    transform: perspective(600px) rotateX(0deg) translateY(2px) !important;
    box-shadow:
        0 2px 4px rgba(0,0,0,0.5),
        0 0 0 rgba(0,229,255,0) !important;
    border-bottom-width: 1px !important;
}

[data-testid="stSidebar"] .stButton > button:focus {
    box-shadow: 0 0 0 2px rgba(0,229,255,0.25) !important;
    outline: none !important;
}

/* ── Main content buttons ── */
.stButton > button {
    background: linear-gradient(135deg, var(--accent2), #4f46e5) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-family: 'Space Mono', monospace !important;
    font-size: 0.8rem !important;
    padding: 0.5rem 1.5rem !important;
    transition: all 0.2s !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 24px rgba(124,58,237,0.45) !important;
}

h1, h2, h3 { font-family: 'Space Mono', monospace !important; }
h1 { color: var(--accent) !important; letter-spacing: -1px; }
h2 { color: var(--text) !important; }
h3 { color: var(--accent) !important; font-size: 1rem !important; }

.flow-card {
    background: var(--bg2); border: 1px solid var(--border);
    border-radius: 12px; padding: 1.2rem 1.5rem;
    margin-bottom: 1rem; transition: border-color 0.2s;
}
.flow-card:hover { border-color: var(--accent); }

.feature-tag {
    display: inline-block; background: rgba(0,229,255,0.12);
    color: var(--accent); border: 1px solid rgba(0,229,255,0.3);
    border-radius: 20px; padding: 2px 12px;
    font-size: 0.75rem; font-family: 'Space Mono', monospace; margin: 2px;
}
.sub-tag  { background: rgba(124,58,237,0.12); color: #a78bfa; border-color: rgba(124,58,237,0.3); }
.safe-tag { background: rgba(16,185,129,0.12); color: var(--accent3); border-color: rgba(16,185,129,0.3); }
.warn-tag { background: rgba(240,136,62,0.12); color: var(--warn); border-color: rgba(240,136,62,0.3); }

.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stSelectbox > div > div {
    background: var(--bg3) !important; border: 1px solid var(--border) !important;
    color: var(--text) !important; border-radius: 8px !important;
    font-family: 'Inter', sans-serif !important;
}
[data-testid="stFileUploader"] {
    background: var(--bg3) !important; border: 2px dashed var(--border) !important;
    border-radius: 12px !important;
}
[data-testid="stMetric"] {
    background: var(--bg2) !important; border: 1px solid var(--border) !important;
    border-radius: 10px !important; padding: 1rem !important;
}
code, pre {
    background: var(--bg3) !important; color: var(--accent) !important;
    font-family: 'Space Mono', monospace !important; border-radius: 6px !important;
}
hr { border-color: var(--border) !important; }
.stAlert { border-radius: 10px !important; }
.stSpinner > div { border-top-color: var(--accent) !important; }
.stTabs [data-baseweb="tab"] { font-family: 'Space Mono', monospace !important; color: var(--text2) !important; }
.stTabs [aria-selected="true"] { color: var(--accent) !important; border-bottom-color: var(--accent) !important; }
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: var(--bg); }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }
</style>
""", unsafe_allow_html=True)


def render_header():
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown("# 🧠 AI Workflow Intelligence Engine")
        st.markdown(
            "<p style='color:#8b949e;font-size:0.95rem;margin-top:-10px'>"
            "Upload your project — describe a feature — get a complete, conflict-free implementation workflow</p>",
            unsafe_allow_html=True,
        )
    with col2:
        st.metric("📁 Files", len(st.session_state.get("uploaded_files", [])))
        st.metric("⚡ Features", len(st.session_state.get("features_index", {})))


def _active_style(key: str, active: bool):
    """Inject CSS to highlight the active nav button by its Streamlit key."""
    if not active:
        return
    st.markdown(
        "<style>"
        "[data-testid='stSidebar'] button[kind='secondary'][data-testid='baseButton-secondary']"
        ":has(+ * [data-testid='" + key + "']),"
        "div[data-testid='stSidebar'] div:has(> div > button[key='" + key + "']) button {"
        "background: linear-gradient(145deg, #0d2233, #0a1a2e) !important;"
        "border-color: #00e5ff !important;"
        "border-left: 3px solid #00e5ff !important;"
        "color: #00e5ff !important;"
        "font-weight: 700 !important;"
        "box-shadow: 0 4px 16px rgba(0,229,255,0.2), 0 1px 0 rgba(0,229,255,0.1) inset !important;"
        "}"
        "</style>",
        unsafe_allow_html=True,
    )


def main():
    if "uploaded_files" not in st.session_state:
        st.session_state.uploaded_files = []
    if "features_index" not in st.session_state:
        from utils.project_store import get_features_index
        st.session_state.features_index = get_features_index()
    if "project_context" not in st.session_state:
        st.session_state.project_context = ""
    if "flow_history" not in st.session_state:
        from utils.project_store import get_all_workflows
        st.session_state.flow_history = get_all_workflows()
    if "current_page" not in st.session_state:
        st.session_state.current_page = "Upload Project"

    render_header()
    st.markdown("---")

    # ── Sidebar ────────────────────────────────────────────────────────────────
    with st.sidebar:
        # Brand header
        st.markdown("""
        <div style='padding:18px 14px 14px;border-bottom:1px solid #2a2f3e;margin-bottom:10px;'>
            <div style='display:flex;align-items:center;gap:10px;'>
                <div style='width:36px;height:36px;
                     background:linear-gradient(135deg,#00e5ff22,#7c3aed44);
                     border:1px solid #00e5ff44;
                     border-radius:10px;display:flex;align-items:center;
                     justify-content:center;font-size:18px;
                     box-shadow:0 4px 12px rgba(0,229,255,0.15);'>🧠</div>
                <div>
                    <div style='color:#e6edf3;font-size:13px;font-weight:700;
                         font-family:Inter,sans-serif;letter-spacing:0.3px;'>
                        AI Workflow Engine</div>
                    <div style='color:#8b949e;font-size:10px;margin-top:2px;
                         letter-spacing:0.5px;text-transform:uppercase;'>
                        Intelligence Platform</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        cur = st.session_state.current_page

        # Nav items — History intentionally excluded
        nav_items = [
            ("Upload Project",  "📤  Upload Project"),
            ("Analyze Feature", "⚡  Analyze Feature"),
            ("Flow Map",        "🗺️  Flow Map"),
            ("Settings",        "⚙️  Settings"),
        ]

        for page_key, label in nav_items:
            active = cur == page_key
            btn_key = "nav_" + page_key.replace(" ", "_")

            # Active state: inject targeted CSS using the button key
            if active:
                st.markdown(
                    "<style>"
                    "[data-testid='stSidebar'] div[data-testid='stVerticalBlock'] "
                    "div[data-testid='stVerticalBlock'] button[kind='secondary']."
                    + btn_key + " {"
                    "background:red!important;}"
                    # Use nth-of-type workaround: target by aria-label
                    "[data-testid='stSidebar'] button[aria-label='" + label + "'] {"
                    "background: linear-gradient(145deg,#0c1f30,#091624) !important;"
                    "border-color: #00e5ff !important;"
                    "border-left: 3px solid #00e5ff !important;"
                    "color: #00e5ff !important;"
                    "font-weight: 700 !important;"
                    "box-shadow: 0 4px 20px rgba(0,229,255,0.18),"
                    "            0 1px 0 rgba(0,229,255,0.08) inset !important;"
                    "}"
                    "</style>",
                    unsafe_allow_html=True,
                )

            if st.button(label, key=btn_key, use_container_width=True):
                st.session_state.current_page = page_key
                st.rerun()

        st.markdown("<div style='border-top:1px solid #2a2f3e;margin:10px 0;'></div>", unsafe_allow_html=True)

        # Stats row
        total_files    = len(st.session_state.get("uploaded_files", []))
        total_features = len(st.session_state.get("features_index", {}))
        total_analyzed = len(st.session_state.get("flow_history", []))
        st.markdown(
            "<div style='display:grid;grid-template-columns:1fr 1fr 1fr;gap:5px;padding:0 2px;margin-bottom:10px;'>"
            + "".join([
                "<div style='background:#0d1117;padding:8px 4px;border-radius:8px;text-align:center;"
                "border:1px solid #2a2f3e;'>"
                "<div style='color:" + c + ";font-size:17px;font-weight:700;font-family:Space Mono;'>" + str(v) + "</div>"
                "<div style='color:#8b949e;font-size:9px;margin-top:2px;text-transform:uppercase;letter-spacing:0.5px;'>" + lbl + "</div>"
                "</div>"
                for v, c, lbl in [
                    (total_files,    "#00e5ff", "Files"),
                    (total_features, "#a78bfa", "Features"),
                    (total_analyzed, "#10b981", "Analyzed"),
                ]
            ])
            + "</div>",
            unsafe_allow_html=True,
        )

        # Loaded files
        if st.session_state.uploaded_files:
            st.markdown(
                "<div style='color:#8b949e;font-size:10px;font-weight:600;text-transform:uppercase;"
                "letter-spacing:0.8px;padding:0 4px;margin-bottom:5px;'>Loaded Files</div>",
                unsafe_allow_html=True,
            )
            for f in st.session_state.uploaded_files[:5]:
                st.markdown(
                    "<div style='padding:4px 8px;margin:1px 0;border-radius:5px;background:#0d1117;"
                    "border:1px solid #2a2f3e;color:#8b949e;font-size:11px;"
                    "white-space:nowrap;overflow:hidden;text-overflow:ellipsis;'>📄 " + f + "</div>",
                    unsafe_allow_html=True,
                )
            if len(st.session_state.uploaded_files) > 5:
                st.markdown(
                    "<div style='color:#8b949e;font-size:10px;padding:3px 4px;'>"
                    "+ " + str(len(st.session_state.uploaded_files) - 5) + " more</div>",
                    unsafe_allow_html=True,
                )
            st.markdown("<div style='border-top:1px solid #2a2f3e;margin:10px 0;'></div>", unsafe_allow_html=True)

        # ChromaDB badge
        try:
            from utils.vector_store import get_stats
            vs = get_stats()
            if vs["available"]:
                st.markdown(
                    "<div style='background:#0d1117;border:1px solid #10b98144;border-radius:8px;"
                    "padding:8px 10px;margin-bottom:8px;'>"
                    "<div style='color:#10b981;font-size:11px;font-weight:600;'>💾 ChromaDB Connected</div>"
                    "<div style='color:#8b949e;font-size:10px;margin-top:2px;'>"
                    + str(vs['total_documents']) + " docs · " + str(vs['total_chunks']) + " vectors</div></div>",
                    unsafe_allow_html=True,
                )
        except Exception:
            pass

        # Clear / Refresh
        c1, c2 = st.columns(2)
        with c1:
            if st.button("🗑️ Clear", use_container_width=True, key="clear_all_sidebar"):
                st.session_state.uploaded_files = []
                st.session_state.features_index = {}
                st.session_state.project_context = ""
                st.session_state.flow_history = []
                st.rerun()
        with c2:
            if st.button("🔄 Refresh", use_container_width=True, key="refresh_sidebar"):
                st.rerun()

    # ── Route ──────────────────────────────────────────────────────────────────
    route = st.session_state.current_page
    if "Upload" in route:
        from pages.upload_page import render; render()
    elif "Analyze" in route:
        from pages.analyze_page import render; render()
    elif "Flow Map" in route:
        from pages.flowmap_page import render; render()
    elif "History" in route:
        from pages.history_page import render; render()
    elif "Settings" in route:
        from pages.settings_page import render; render()


if __name__ == "__main__":
    main()
