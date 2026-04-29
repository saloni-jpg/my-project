"""
SmartQueue - Digital Queue & Token Management System
Main application entry point.
"""

import streamlit as st
from database import init_db

# ─── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="SmartQueue",
    page_icon="🎟️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Initialize DB ─────────────────────────────────────────────────────────────
init_db()

# ─── Global CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Syne:wght@400;600;700;800&display=swap');

/* ── Root Variables ── */
:root {
    --bg:        #0a0e17;
    --surface:   #111827;
    --surface2:  #1a2235;
    --border:    #1e2d45;
    --accent:    #00d4ff;
    --accent2:   #7c3aed;
    --green:     #10b981;
    --yellow:    #f59e0b;
    --red:       #ef4444;
    --text:      #e2e8f0;
    --muted:     #64748b;
    --mono:      'Space Mono', monospace;
    --sans:      'Syne', sans-serif;
}

/* ── Base Overrides ── */
html, body, [class*="css"] {
    font-family: var(--sans);
    background-color: var(--bg) !important;
    color: var(--text) !important;
}

.stApp {
    background: var(--bg);
    background-image:
        radial-gradient(ellipse 80% 50% at 20% -10%, rgba(0,212,255,0.07) 0%, transparent 60%),
        radial-gradient(ellipse 60% 40% at 80% 110%, rgba(124,58,237,0.07) 0%, transparent 60%);
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border);
}
[data-testid="stSidebar"] * { color: var(--text) !important; }

/* ── Inputs ── */
.stTextInput > div > div > input,
.stSelectbox > div > div,
.stTextArea > div > div > textarea {
    background: var(--surface2) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    color: var(--text) !important;
    font-family: var(--sans) !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 2px rgba(0,212,255,0.15) !important;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, var(--accent), var(--accent2)) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 8px !important;
    font-family: var(--mono) !important;
    font-weight: 700 !important;
    letter-spacing: 0.05em !important;
    padding: 0.6rem 1.4rem !important;
    transition: all 0.2s ease !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 24px rgba(0,212,255,0.3) !important;
}

/* ── Metric Cards ── */
[data-testid="stMetric"] {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    padding: 1rem 1.2rem !important;
}
[data-testid="stMetric"] label { color: var(--muted) !important; font-family: var(--mono) !important; font-size: 0.75rem !important; }
[data-testid="stMetricValue"] { color: var(--accent) !important; font-family: var(--mono) !important; }

/* ── Dataframe ── */
[data-testid="stDataFrame"] {
    background: var(--surface) !important;
    border-radius: 12px !important;
    border: 1px solid var(--border) !important;
}

/* ── Dividers ── */
hr { border-color: var(--border) !important; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: var(--bg); }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }

/* ── Custom card ── */
.sq-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    transition: border-color 0.2s;
}
.sq-card:hover { border-color: var(--accent); }

.sq-token-badge {
    font-family: var(--mono);
    font-size: 3.5rem;
    font-weight: 700;
    color: var(--accent);
    letter-spacing: 0.1em;
    text-shadow: 0 0 40px rgba(0,212,255,0.4);
}

.sq-label {
    font-family: var(--mono);
    font-size: 0.7rem;
    letter-spacing: 0.15em;
    color: var(--muted);
    text-transform: uppercase;
}

.status-waiting  { color: var(--yellow); }
.status-serving  { color: var(--accent); }
.status-completed{ color: var(--green); }
.status-skipped  { color: var(--red); }

.sq-now-serving {
    background: linear-gradient(135deg, rgba(0,212,255,0.1), rgba(124,58,237,0.1));
    border: 2px solid var(--accent);
    border-radius: 20px;
    padding: 2rem;
    text-align: center;
}

.pulse {
    animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
}
@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.5; }
}

.stRadio > div { flex-direction: row; gap: 1rem; }
.stRadio > div > label {
    background: var(--surface2) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    padding: 0.4rem 1rem !important;
    cursor: pointer;
}
</style>
""", unsafe_allow_html=True)

# ─── Sidebar Navigation ─────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding: 1rem 0 2rem;'>
        <div style='font-family: var(--mono); font-size:2rem; color: var(--accent);'>🎟️</div>
        <div style='font-family: var(--sans); font-size:1.4rem; font-weight:800; color: var(--text);'>SmartQueue</div>
        <div style='font-family: var(--mono); font-size:0.65rem; color: var(--muted); letter-spacing:0.2em;'>DIGITAL TOKEN SYSTEM</div>
    </div>
    """, unsafe_allow_html=True)

    page = st.radio(
        "Navigate",
        ["🏠  Home", "🎟️  Get Token", "📊  Queue Status", "🖥️  Admin Panel", "📈  Analytics"],
        label_visibility="collapsed"
    )
    st.markdown("---")
    st.markdown(f"""
    <div style='font-family: var(--mono); font-size:0.65rem; color: var(--muted); text-align:center;'>
        MIT-WPU · TYBCA 2025-26<br>Saloni Arage · 1132230927
    </div>
    """, unsafe_allow_html=True)

# ─── Page Routing ──────────────────────────────────────────────────────────────
if "🏠" in page:
    from pages_home import show_home
    show_home()
elif "🎟️" in page:
    from pages_get_token import show_get_token
    show_get_token()
elif "📊" in page:
    from pages_queue_status import show_queue_status
    show_queue_status()
elif "🖥️" in page:
    from pages_admin import show_admin
    show_admin()
elif "📈" in page:
    from pages_analytics import show_analytics
    show_analytics()