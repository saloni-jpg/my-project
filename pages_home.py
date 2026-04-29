"""SmartQueue - Home Page"""

import streamlit as st
from database import get_daily_stats, get_current_token, get_queue
from datetime import datetime


def show_home():
    st.markdown("""
    <div style='padding: 2rem 0 1rem;'>
        <div class='sq-label'>WELCOME TO</div>
        <h1 style='font-family: var(--sans); font-size: 3rem; font-weight: 800;
                   background: linear-gradient(135deg, var(--accent), var(--accent2));
                   -webkit-background-clip: text; -webkit-text-fill-color: transparent;
                   margin: 0.2rem 0;'>SmartQueue</h1>
        <div style='font-family: var(--mono); color: var(--muted); font-size: 0.9rem;'>
            Digital Queue & Token Management System
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # ── Now Serving Banner ──────────────────────────────────────────────────
    current = get_current_token()
    col1, col2 = st.columns([1, 1])

    with col1:
        if current:
            st.markdown(f"""
            <div class="sq-now-serving">
                <div class="sq-label" style="margin-bottom:0.5rem;">NOW SERVING</div>
                <div class="sq-token-badge pulse">{current}</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="sq-card" style="text-align:center; padding:2rem;">
                <div class="sq-label" style="margin-bottom:0.5rem;">NOW SERVING</div>
                <div class="sq-token-badge" style="color:var(--muted);">— — —</div>
                <div style="color:var(--muted); font-size:0.82rem; margin-top:0.5rem; font-family:var(--mono);">No token currently being served</div>
            </div>
            """, unsafe_allow_html=True)

    with col2:
        stats = get_daily_stats()
        queue = get_queue()
        st.markdown(f"""
        <div class="sq-card">
            <div class="sq-label" style="margin-bottom:1rem;">TODAY'S SUMMARY — {datetime.now().strftime("%d %b %Y")}</div>
            <div style="display:grid; grid-template-columns:1fr 1fr; gap:1rem;">
                <div>
                    <div style="font-family:var(--mono); font-size:2rem; font-weight:700; color:var(--accent);">{stats['total']}</div>
                    <div class="sq-label">TOTAL TOKENS</div>
                </div>
                <div>
                    <div style="font-family:var(--mono); font-size:2rem; font-weight:700; color:var(--green);">{stats['completed']}</div>
                    <div class="sq-label">COMPLETED</div>
                </div>
                <div>
                    <div style="font-family:var(--mono); font-size:2rem; font-weight:700; color:var(--yellow);">{stats['waiting']}</div>
                    <div class="sq-label">WAITING</div>
                </div>
                <div>
                    <div style="font-family:var(--mono); font-size:2rem; font-weight:700; color:var(--red);">{stats['skipped']}</div>
                    <div class="sq-label">SKIPPED</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # ── Features ────────────────────────────────────────────────────────────
    st.markdown('<div class="sq-label" style="margin-bottom:1rem;">SYSTEM FEATURES</div>', unsafe_allow_html=True)
    f1, f2, f3, f4 = st.columns(4)

    features = [
        ("🎟️", "Token Generation", "Get a unique digital token instantly with your name and purpose."),
        ("📡", "Real-Time Status", "Live queue updates — see current token and your position."),
        ("🖥️", "Admin Control", "Manage queue flow, call next token, skip, and monitor."),
        ("📈", "Analytics", "Daily and weekly statistics with visual insights."),
    ]
    for col, (icon, title, desc) in zip([f1, f2, f3, f4], features):
        with col:
            st.markdown(f"""
            <div class="sq-card" style="text-align:center; min-height:160px;">
                <div style="font-size:2rem; margin-bottom:0.5rem;">{icon}</div>
                <div style="font-family:var(--sans); font-weight:700; margin-bottom:0.3rem; font-size:0.95rem;">{title}</div>
                <div style="font-family:var(--mono); font-size:0.72rem; color:var(--muted);">{desc}</div>
            </div>
            """, unsafe_allow_html=True)

    # ── Upcoming tokens preview ──────────────────────────────────────────────
    if queue:
        st.markdown("---")
        st.markdown('<div class="sq-label" style="margin-bottom:1rem;">NEXT IN QUEUE</div>', unsafe_allow_html=True)
        preview_cols = st.columns(min(len(queue), 5))
        for i, (col, token) in enumerate(zip(preview_cols, queue[:5])):
            with col:
                st.markdown(f"""
                <div class="sq-card" style="text-align:center;">
                    <div style="font-family:var(--mono); font-size:1.4rem; font-weight:700; color:{'var(--accent)' if i==0 else 'var(--text)'};">
                        {token['token_number']}
                    </div>
                    <div style="font-size:0.75rem; color:var(--muted); font-family:var(--mono); margin-top:0.3rem;">
                        {token['user_name'][:12]}
                    </div>
                    <div style="font-size:0.7rem; color:var(--yellow); font-family:var(--mono);">#{i+1}</div>
                </div>
                """, unsafe_allow_html=True)