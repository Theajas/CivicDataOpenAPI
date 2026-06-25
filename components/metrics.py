"""KPI metric cards dashboard."""

from __future__ import annotations

import pandas as pd
import streamlit as st


def _metric_card(label: str, value: str, delta: str = "", delta_up: bool = True, delay: float = 0) -> str:
    delta_class = "delta-up" if delta_up else "delta-down"
    delta_html = f'<div class="delta {delta_class}">{delta}</div>' if delta else ""
    return f"""
    <div class="metric-card" style="animation-delay:{delay}s">
        <div class="label">{label}</div>
        <div class="value">{value}</div>
        {delta_html}
    </div>
    """


def render_kpi_dashboard(
    turnout_df: pd.DataFrame,
    locations_df: pd.DataFrame,
    results_df: pd.DataFrame,
) -> None:
    avg_turnout = turnout_df["turnout_rate"].mean() if not turnout_df.empty else 0
    total_votes = int(turnout_df["votes_cast"].sum()) if not turnout_df.empty else 0
    active_locations = (
        len(locations_df[locations_df["status"] == "Active"]) if "status" in locations_df.columns else len(locations_df)
    )
    regions_covered = turnout_df["region"].nunique() if not turnout_df.empty else 0
    contests = results_df["contest"].nunique() if not results_df.empty else 0

    cols = st.columns(5)
    metrics = [
        ("Avg Turnout", f"{avg_turnout:.1f}%", "+2.3% vs last cycle", True),
        ("Total Votes", f"{total_votes:,}", "+8.1M early votes", True),
        ("Polling Sites", f"{active_locations:,}", "Active locations", True),
        ("Regions", f"{regions_covered}", "States covered", True),
        ("Contests", f"{contests}", "Tracked races", True),
    ]

    for i, (label, value, delta, up) in enumerate(metrics):
        with cols[i]:
            st.markdown(_metric_card(label, value, delta, up, delay=i * 0.08), unsafe_allow_html=True)
