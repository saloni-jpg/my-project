"""SmartQueue - Admin Control Panel"""

import streamlit as st
import pandas as pd
from database import (
    call_next_token, skip_token, get_current_token, get_queue,
    get_all_tokens_today, get_daily_stats, reset_queue
)

ADMIN_PASSWORD = "admin123"


def show_admin():
    st.markdown("""
    <div style='padding: 1.5rem 0 0.5rem;'>
        <div class='sq-label'>ADMIN MODULE</div>
        <h2 style='font-family:var(--sans); font-weight:800; font-size:2rem; margin:0.2rem 0;'>Control Panel</h2>
        <div style='font-family:var(--mono); color:var(--muted); font-size:0.85rem;'>
            Manage token flow, call next, skip, view queue
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")

    if "admin_authenticated" not in st.session_state:
        st.session_state["admin_authenticated"] = False

    if not st.session_state["admin_authenticated"]:
        col_c, col_f, col_c2 = st.columns([1, 1, 1])
        with col_f:
            st.markdown("""
            <div class="sq-card" style="text-align:center; padding:2rem;">
                <div style="font-size:2rem; margin-bottom:1rem;">🔐</div>
                <div style="font-family:var(--sans); font-weight:700; margin-bottom:1.5rem;">Admin Login</div>
            </div>
            """, unsafe_allow_html=True)
            pwd = st.text_input("Password", type="password", placeholder="Enter admin password")
            if st.button("Login", use_container_width=True):
                if pwd == ADMIN_PASSWORD:
                    st.session_state["admin_authenticated"] = True
                    st.success("Access granted!")
                    st.rerun()
                else:
                    st.error("Incorrect password. Try: admin123")
        return

    current = get_current_token()
    queue = get_queue()
    stats = get_daily_stats()

    col_a, col_b, col_c, col_d = st.columns(4)
    with col_a:
        if st.button("▶️  Call Next Token", use_container_width=True):
            result = call_next_token()
            if result:
                st.success(f"Now serving: **{result['token_number']}** — {result['user_name']}")
                st.rerun()
            else:
                st.warning("No more tokens in queue!")
    with col_b:
        if st.button("⏭️  Skip Current", use_container_width=True):
            if current:
                skip_token()
                st.warning(f"Token {current} skipped.")
                st.rerun()
            else:
                st.info("No token is currently being served.")
    with col_c:
        if st.button("🔄  Refresh", use_container_width=True):
            st.rerun()
    with col_d:
        if st.button("🚪  Logout", use_container_width=True):
            st.session_state["admin_authenticated"] = False
            st.rerun()

    st.markdown("---")

    col_now, col_stats = st.columns([1, 2], gap="large")
    with col_now:
        st.markdown('<div class="sq-label" style="margin-bottom:0.5rem;">⚡ NOW SERVING</div>', unsafe_allow_html=True)
        if current:
            st.markdown(f"""
            <div class="sq-now-serving">
                <div class="sq-token-badge">{current}</div>
                <div style="margin-top:0.8rem;">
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
                <div style="font-size:2rem;">—</div>
                <div style="font-family:var(--mono); color:var(--muted); font-size:0.85rem; margin-top:0.5rem;">
                    No token serving.<br>Press "Call Next" to begin.
                </div>
            </div>
            """, unsafe_allow_html=True)

    with col_stats:
        st.markdown('<div class="sq-label" style="margin-bottom:0.5rem;">📊 TODAY\'S STATS</div>', unsafe_allow_html=True)
        s1, s2, s3, s4 = st.columns(4)
        s1.metric("Total", stats["total"])
        s2.metric("Completed", stats["completed"])
        s3.metric("Waiting", stats["waiting"])
        s4.metric("Skipped", stats["skipped"])

    st.markdown("---")

    col_w, col_all = st.columns([1, 1], gap="large")
    with col_w:
        st.markdown(f'<div class="sq-label" style="margin-bottom:0.8rem;">📋 WAITING QUEUE ({len(queue)})</div>', unsafe_allow_html=True)
        if not queue:
            st.markdown("""
            <div class="sq-card" style="text-align:center; padding:1.5rem;">
                <div style="font-family:var(--mono); color:var(--muted);">Queue is empty</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            for i, token in enumerate(queue):
                st.markdown(f"""
                <div class="sq-card" style="display:flex; align-items:center; gap:1rem; padding:0.8rem 1.2rem;">
                    <div style="font-family:var(--mono); color:var(--muted); min-width:1.5rem;">#{i+1}</div>
                    <div style="font-family:var(--mono); font-weight:700; color:var(--accent); min-width:4.5rem;">{token['token_number']}</div>
                    <div style="flex:1;">
                        <div style="font-size:0.88rem; font-weight:600;">{token['user_name']}</div>
                        <div style="font-family:var(--mono); font-size:0.7rem; color:var(--muted);">{token['purpose']}</div>
                    </div>
                    <div style="font-family:var(--mono); font-size:0.7rem; color:var(--muted);">{token['created_at'][11:16]}</div>
                </div>
                """, unsafe_allow_html=True)

    with col_all:
        st.markdown('<div class="sq-label" style="margin-bottom:0.8rem;">📁 ALL TOKENS TODAY</div>', unsafe_allow_html=True)
        all_tokens = get_all_tokens_today()
        if all_tokens:
            status_emoji = {
                "waiting": "🟡 Waiting",
                "serving": "🔵 Serving",
                "completed": "🟢 Completed",
                "skipped": "🔴 Skipped"
            }
            rows = []
            for t in all_tokens:
                rows.append({
                    "Token": t["token_number"],
                    "Name": t["user_name"],
                    "Purpose": t["purpose"],
                    "Status": status_emoji.get(t["status"], t["status"]),
                    "Issued": t["created_at"][11:16],
                    "Served": t["served_at"][11:16] if t["served_at"] else "—",
                })
            df = pd.DataFrame(rows)
            st.dataframe(df, use_container_width=True, hide_index=True, height=380)
        else:
            st.markdown("""
            <div class="sq-card" style="text-align:center; padding:1.5rem;">
                <div style="font-family:var(--mono); color:var(--muted);">No tokens yet today</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")
    with st.expander("⚠️  Danger Zone — Reset Queue"):
        st.warning("This will delete ALL tokens for today. This action cannot be undone.")
        confirm = st.text_input("Type RESET to confirm")
        if st.button("🗑️ Reset Today's Queue", type="primary"):
            if confirm == "RESET":
                reset_queue()
                st.success("Today's queue has been reset.")
                st.rerun()
            else:
                st.error("Type RESET to confirm.") 