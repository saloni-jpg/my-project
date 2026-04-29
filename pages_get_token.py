"""SmartQueue - Get Token Page"""

import streamlit as st
from database import add_token, get_queue, get_token_position, get_token_details


PURPOSES = [
    "General Inquiry",
    "Bill Payment",
    "Account Opening",
    "Document Submission",
    "Certificate Collection",
    "Medical Consultation",
    "Fee Payment",
    "Complaint / Grievance",
    "Other",
]


def show_get_token():
    st.markdown("""
    <div style='padding: 1.5rem 0 0.5rem;'>
        <div class='sq-label'>USER MODULE</div>
        <h2 style='font-family:var(--sans); font-weight:800; font-size:2rem; margin:0.2rem 0;'>Get Your Token</h2>
        <div style='font-family:var(--mono); color:var(--muted); font-size:0.85rem;'>
            Fill in your details and join the digital queue
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")

    col_form, col_info = st.columns([1, 1], gap="large")

    with col_form:
        st.markdown('<div class="sq-card">', unsafe_allow_html=True)
        st.markdown('<div class="sq-label" style="margin-bottom:1rem;">📝 YOUR DETAILS</div>', unsafe_allow_html=True)

        name = st.text_input("Full Name", placeholder="e.g. Saloni Arage", key="token_name")
        purpose = st.selectbox("Purpose of Visit", PURPOSES, key="token_purpose")

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🎟️  Generate My Token", use_container_width=True):
            if not name.strip():
                st.error("Please enter your name.")
            else:
                result = add_token(name.strip(), purpose)
                st.session_state["last_token"] = result["token_number"]
                st.session_state["last_name"] = name.strip()
                st.session_state["last_purpose"] = purpose
                st.success(f"Token **{result['token_number']}** generated! You are #{result['position']} in queue.")
                st.balloons()

        st.markdown('</div>', unsafe_allow_html=True)

        # Show generated token
        if "last_token" in st.session_state:
            token_number = st.session_state["last_token"]
            details = get_token_details(token_number)
            position = get_token_position(token_number)

            if details:
                status = details["status"]
                status_color = {
                    "waiting": "var(--yellow)",
                    "serving": "var(--accent)",
                    "completed": "var(--green)",
                    "skipped": "var(--red)",
                }.get(status, "var(--muted)")

                st.markdown(f"""
                <div class="sq-now-serving" style="margin-top:1.5rem; text-align:center;">
                    <div class="sq-label">YOUR TOKEN</div>
                    <div class="sq-token-badge" style="{'animation: pulse 2s infinite;' if status=='waiting' else ''}">{token_number}</div>
                    <div style="margin-top:1rem; display:grid; grid-template-columns:1fr 1fr; gap:0.5rem; font-family:var(--mono); font-size:0.8rem;">
                        <div>
                            <div class="sq-label">NAME</div>
                            <div>{st.session_state['last_name']}</div>
                        </div>
                        <div>
                            <div class="sq-label">STATUS</div>
                            <div style="color:{status_color}; font-weight:700;">{status.upper()}</div>
                        </div>
                        <div>
                            <div class="sq-label">PURPOSE</div>
                            <div>{st.session_state['last_purpose']}</div>
                        </div>
                        <div>
                            <div class="sq-label">POSITION</div>
                            <div style="color:var(--accent);">#{position if status=='waiting' else '—'}</div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

    with col_info:
        # Current queue display
        queue = get_queue()
        st.markdown('<div class="sq-label" style="margin-bottom:1rem;">📋 CURRENT WAITING QUEUE</div>', unsafe_allow_html=True)

        if not queue:
            st.markdown("""
            <div class="sq-card" style="text-align:center; padding:2rem;">
                <div style="font-size:2rem;">✅</div>
                <div style="font-family:var(--mono); color:var(--muted); margin-top:0.5rem;">No one waiting right now!</div>
                <div style="font-family:var(--mono); color:var(--muted); font-size:0.75rem;">Be the first to get a token.</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            for i, token in enumerate(queue):
                highlight = "border-color: var(--accent);" if token["token_number"] == st.session_state.get("last_token") else ""
                st.markdown(f"""
                <div class="sq-card" style="display:flex; align-items:center; gap:1rem; padding:1rem 1.2rem; {highlight}">
                    <div style="font-family:var(--mono); font-size:1.1rem; font-weight:700; color:var(--muted); min-width:2rem;">#{i+1}</div>
                    <div style="font-family:var(--mono); font-size:1.3rem; font-weight:700; color:var(--accent); min-width:5rem;">{token['token_number']}</div>
                    <div style="flex:1;">
                        <div style="font-weight:600; font-size:0.9rem;">{token['user_name']}</div>
                        <div style="font-family:var(--mono); font-size:0.72rem; color:var(--muted);">{token['purpose']}</div>
                    </div>
                    <div style="font-family:var(--mono); font-size:0.7rem; color:var(--muted);">{token['created_at'][11:16]}</div>
                </div>
                """, unsafe_allow_html=True)

        if st.button("🔄  Refresh Queue", use_container_width=True):
            st.rerun()