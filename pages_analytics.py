"""SmartQueue - Analytics Page"""

import streamlit as st
from database import get_daily_stats, get_weekly_stats, get_all_tokens_today
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
from datetime import datetime


def dark_fig(figsize=(7, 4)):
    """Create a matplotlib figure with dark theme matching app."""
    fig, ax = plt.subplots(figsize=figsize)
    fig.patch.set_facecolor("#111827")
    ax.set_facecolor("#1a2235")
    ax.tick_params(colors="#64748b", labelsize=8)
    ax.spines[:].set_color("#1e2d45")
    ax.xaxis.label.set_color("#64748b")
    ax.yaxis.label.set_color("#64748b")
    ax.title.set_color("#e2e8f0")
    return fig, ax


def show_analytics():
    st.markdown("""
    <div style='padding: 1.5rem 0 0.5rem;'>
        <div class='sq-label'>ANALYTICS MODULE</div>
        <h2 style='font-family:var(--sans); font-weight:800; font-size:2rem; margin:0.2rem 0;'>Reports & Insights</h2>
        <div style='font-family:var(--mono); color:var(--muted); font-size:0.85rem;'>
            Token statistics, service efficiency, and daily trends
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")

    stats = get_daily_stats()
    weekly = get_weekly_stats()
    all_today = get_all_tokens_today()

    # ── Today's KPIs ─────────────────────────────────────────────────────────
    st.markdown('<div class="sq-label" style="margin-bottom:0.5rem;">TODAY\'S OVERVIEW</div>', unsafe_allow_html=True)
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Total Issued", stats["total"])
    k2.metric("Completed", stats["completed"])
    k3.metric("Waiting", stats["waiting"])
    k4.metric("Serving", stats["serving"])
    k5.metric("Skipped", stats["skipped"])

    efficiency = (stats["completed"] / stats["total"] * 100) if stats["total"] > 0 else 0
    st.markdown(f"""
    <div class="sq-card" style="text-align:center; padding:0.8rem;">
        <span class="sq-label">SERVICE EFFICIENCY: </span>
        <span style="font-family:var(--mono); font-weight:700; color:{'var(--green)' if efficiency >= 80 else 'var(--yellow)'};">
            {efficiency:.1f}%
        </span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    col_pie, col_bar = st.columns([1, 1], gap="large")

    # ── Status Donut ─────────────────────────────────────────────────────────
    with col_pie:
        st.markdown('<div class="sq-label" style="margin-bottom:0.5rem;">TODAY\'S STATUS BREAKDOWN</div>', unsafe_allow_html=True)
        labels = ["Completed", "Waiting", "Skipped", "Serving"]
        values = [stats["completed"], stats["waiting"], stats["skipped"], stats["serving"]]
        colors = ["#10b981", "#f59e0b", "#ef4444", "#00d4ff"]

        if sum(values) > 0:
            fig, ax = dark_fig(figsize=(5, 4))
            wedges, texts, autotexts = ax.pie(
                values,
                labels=labels,
                colors=colors,
                autopct=lambda p: f'{p:.0f}%' if p > 0 else '',
                startangle=140,
                pctdistance=0.75,
                wedgeprops=dict(width=0.55, edgecolor="#111827", linewidth=2),
            )
            for t in texts:
                t.set_color("#64748b")
                t.set_fontsize(8)
            for at in autotexts:
                at.set_color("#e2e8f0")
                at.set_fontsize(8)
                at.set_fontweight("bold")
            ax.set_title("Token Status", fontsize=10, pad=10)
            plt.tight_layout()
            st.pyplot(fig, use_container_width=True)
            plt.close()
        else:
            st.info("No tokens yet today.")

    # ── Weekly Bar Chart ──────────────────────────────────────────────────────
    with col_bar:
        st.markdown('<div class="sq-label" style="margin-bottom:0.5rem;">WEEKLY TOKEN TREND</div>', unsafe_allow_html=True)
        if weekly:
            dates = [w["date"][5:] for w in reversed(weekly)]   # MM-DD
            totals = [w["total"] for w in reversed(weekly)]
            completed = [w["completed"] for w in reversed(weekly)]

            fig, ax = dark_fig(figsize=(6, 4))
            x = range(len(dates))
            w = 0.35
            bars1 = ax.bar([i - w/2 for i in x], totals, width=w, color="#7c3aed", alpha=0.8, label="Total")
            bars2 = ax.bar([i + w/2 for i in x], completed, width=w, color="#10b981", alpha=0.8, label="Completed")
            ax.set_xticks(list(x))
            ax.set_xticklabels(dates, rotation=30, ha='right')
            ax.set_ylabel("Tokens", fontsize=8)
            ax.set_title("Last 7 Days", fontsize=10)
            ax.legend(fontsize=8, facecolor="#1a2235", edgecolor="#1e2d45", labelcolor="#e2e8f0")
            ax.grid(axis='y', color="#1e2d45", linestyle="--", alpha=0.5)
            plt.tight_layout()
            st.pyplot(fig, use_container_width=True)
            plt.close()
        else:
            st.info("No weekly data available yet.")

    # ── Hourly Volume ─────────────────────────────────────────────────────────
    if all_today:
        st.markdown("---")
        st.markdown('<div class="sq-label" style="margin-bottom:0.5rem;">HOURLY VOLUME TODAY</div>', unsafe_allow_html=True)

        from collections import Counter
        hours = [t["created_at"][11:13] for t in all_today if t["created_at"]]
        hour_counts = Counter(hours)
        all_hours = [f"{h:02d}" for h in range(9, 19)]
        counts = [hour_counts.get(h, 0) for h in all_hours]

        fig, ax = dark_fig(figsize=(10, 3))
        bars = ax.bar(all_hours, counts, color="#00d4ff", alpha=0.7)
        for bar, count in zip(bars, counts):
            if count > 0:
                ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.1,
                        str(count), ha='center', va='bottom', fontsize=8, color="#e2e8f0")
        ax.set_xlabel("Hour of Day", fontsize=8)
        ax.set_ylabel("Tokens", fontsize=8)
        ax.set_title("Token Issuance by Hour", fontsize=10)
        ax.grid(axis='y', color="#1e2d45", linestyle="--", alpha=0.5)
        plt.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close()

    # ── Purpose Breakdown ─────────────────────────────────────────────────────
    if all_today:
        st.markdown("---")
        st.markdown('<div class="sq-label" style="margin-bottom:0.5rem;">PURPOSE BREAKDOWN</div>', unsafe_allow_html=True)

        from collections import Counter
        purposes = Counter(t["purpose"] for t in all_today)
        labels_p = list(purposes.keys())
        values_p = list(purposes.values())

        fig, ax = dark_fig(figsize=(8, 3))
        colors_p = sns.color_palette("cool", len(labels_p))
        h_bars = ax.barh(labels_p, values_p, color=colors_p, edgecolor="#111827")
        for bar, val in zip(h_bars, values_p):
            ax.text(val + 0.05, bar.get_y() + bar.get_height() / 2,
                    str(val), va='center', fontsize=8, color="#e2e8f0")
        ax.set_xlabel("Tokens", fontsize=8)
        ax.set_title("Tokens by Purpose", fontsize=10)
        ax.grid(axis='x', color="#1e2d45", linestyle="--", alpha=0.5)
        plt.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close()
        