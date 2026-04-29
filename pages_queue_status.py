"""SmartQueue - Queue Status Page (Public Display)"""

import streamlit as st
from database import get_current_token, get_queue, get_token_details, get_token_position
import time


def show_queue_status():
    st.markdown("""
    <div style='padding: 1.5rem 0 0.5rem;'>
        <div class='sq-label'>LIVE DISPLAY</div>
        <h2 style='font-family:var(--sans); font-weight:800; font-size:2rem; margin:0.2rem 0;'>Queue Status</h2>
        <div style='font-family:var(--mono); color:var(--muted); font-size:0.85rem;'>
            Real-time token board — updated on every refresh
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")

    current = get_current_token()
    queue = get_queue()

    # ── Now Serving ─────────────────────────────────────────────────────────
    st.markdown("""
    <div style="text-align:center; padding:0.5rem 0 2rem;">
        <div class="sq-label" style="font-size:0.8rem; letter-spacing:0.3em;">⚡ NOW SERVING</div>
    </div>
    """, unsafe_allow_html=True)

    col_left, col_center, col_right = st.columns([1, 2, 1])
    with col_center:
        if current:
            details = get_token_details(current)
            st.markdown(f"""
            <div class="sq-now-serving">
                <div class="sq-token-badge pulse">{current}</div>
                {'<div style="font-family:var(--mono); font-size:0.9rem; color:var(--muted); margin-top:0.8rem;">'+details['user_name']+'</div>' if details else ''}
                {'<div style="font-family:var(--mono); font-size:0.75rem; color:var(--muted);">'+details['purpose']+'</div>' if details else ''}
                <div style="margin-top:1rem;">
                    <span style="background:rgba(0,212,255,0.15); border:1px solid var(--accent);
                                 border-radius:999px; padding:0.2rem 1rem;
                                 font-family:var(--mono); font-size:0.7rem; color:var(--accent);">
                        ● SERVING
                    </span>
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="sq-now-serving">
                <div style="font-size:3rem;">🕐</div>
                <div style="font-family:var(--mono); font-size:1.2rem; color:var(--muted); margin-top:0.5rem;">Waiting to start</div>
                <div style="font-family:var(--mono); font-size:0.75rem; color:var(--muted);">Admin will call the first token shortly</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("---")

    # ── Check Your Token ────────────────────────────────────────────────────
    col_check, col_queue = st.columns([1, 1], gap="large")

    with col_check:
        st.markdown('<div class="sq-label" style="margin-bottom:0.8rem;">🔍 CHECK YOUR TOKEN</div>', unsafe_allow_html=True)
        check_token = st.text_input("Enter your token number", placeholder="e.g. A001", key="check_tok").upper()

        if check_token:
            details = get_token_details(check_token)
            if details:
                position = get_token_position(check_token)
                status = details["status"]
                status_color = {
                    "waiting": "var(--yellow)",
                    "serving": "var(--accent)",
                    "completed": "var(--green)",
                    "skipped": "var(--red)",
                }.get(status, "var(--muted)")

                msg = {
                    "waiting": f"You are #{position} in queue. Please wait.",
                    "serving": "🎉 It's your turn! Please proceed to the counter.",
                    "completed": "✅ Your token has been served. Thank you!",
                    "skipped": "⚠️ Your token was skipped. Please contact staff.",
                }.get(status, "")

                st.markdown(f"""
                <div class="sq-card" style="border-color:{status_color};">
                    <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:1rem;">
                        <div class="sq-token-badge" style="font-size:2rem;">{check_token}</div>
                        <div style="font-family:var(--mono); color:{status_color}; font-weight:700; font-size:0.85rem;">
                            {status.upper()}
                        </div>
                    </div>
                    <div style="font-family:var(--mono); font-size:0.8rem; color:var(--muted); margin-bottom:0.5rem;">{msg}</div>
                    <div style="font-family:var(--mono); font-size:0.75rem;">
                        <span style="color:var(--muted);">Name: </span>{details['user_name']}<br>
                        <span style="color:var(--muted);">Purpose: </span>{details['purpose']}<br>
                        <span style="color:var(--muted);">Issued at: </span>{details['created_at'][11:16]}
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.warning("Token not found. Please check the number.")

    with col_queue:
        st.markdown('<div class="sq-label" style="margin-bottom:0.8rem;">📋 WAITING LIST</div>', unsafe_allow_html=True)

        if not queue:
            st.markdown("""
            <div class="sq-card" style="text-align:center; padding:2rem;">
                <div style="font-size:2rem;">✅</div>
                <div style="font-family:var(--mono); color:var(--muted); margin-top:0.5rem; font-size:0.85rem;">Queue is clear!</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            for i, token in enumerate(queue):
                bg = "rgba(0,212,255,0.05)" if i == 0 else "transparent"
                st.markdown(f"""
                <div class="sq-card" style="background:{bg}; display:flex; align-items:center; gap:1rem; padding:0.8rem 1.2rem;">
                    <div style="font-family:var(--mono); color:var(--muted); font-size:0.85rem; min-width:1.5rem;">#{i+1}</div>
                    <div style="font-family:var(--mono); font-weight:700; color:var(--accent); min-width:4.5rem;">{token['token_number']}</div>
                    <div style="flex:1;">
                        <div style="font-size:0.88rem; font-weight:600;">{token['user_name']}</div>
                        <div style="font-family:var(--mono); font-size:0.7rem; color:var(--muted);">{token['purpose']}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🔄  Refresh Status", use_container_width=True):
        st.rerun()