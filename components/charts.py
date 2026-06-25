"""Plotly visualizations for civic data."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.theme import THEME

CHART_COLORS = [THEME["primary"], "#2E6BB5", THEME["accent"], "#10B981", "#F59E0B", "#8B5CF6"]


def _apply_chart_theme(fig: go.Figure, dark: bool = False) -> go.Figure:
    bg = "#1E293B" if dark else "#FFFFFF"
    text = "#E2E8F0" if dark else THEME["text"]
    grid = "rgba(148,163,184,0.2)" if dark else "rgba(30,77,146,0.08)"

    fig.update_layout(
        paper_bgcolor=bg,
        plot_bgcolor=bg,
        font=dict(family="Inter, sans-serif", color=text, size=12),
        margin=dict(l=40, r=20, t=50, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    fig.update_xaxes(showgrid=True, gridcolor=grid, zeroline=False)
    fig.update_yaxes(showgrid=True, gridcolor=grid, zeroline=False)
    return fig


def render_turnout_trend(df: pd.DataFrame, dark: bool = False) -> None:
    if df.empty:
        st.warning("No turnout data for selected filters.")
        return

    agg = (
        df.groupby(["date", "region"], as_index=False)["turnout_rate"]
        .mean()
        .sort_values("date")
    )

    fig = px.line(
        agg,
        x="date",
        y="turnout_rate",
        color="region",
        markers=True,
        title="Voter Turnout Trends by Region",
        labels={"turnout_rate": "Turnout Rate (%)", "date": "Election Date", "region": "Region"},
        color_discrete_sequence=CHART_COLORS,
    )
    fig.update_traces(line=dict(width=2.5), marker=dict(size=7))
    _apply_chart_theme(fig, dark)
    st.plotly_chart(fig, use_container_width=True)


def render_results_comparison(df: pd.DataFrame, dark: bool = False) -> None:
    if df.empty:
        st.warning("No results data for selected filters.")
        return

    # Top parties by total votes
    agg = (
        df.groupby("party", as_index=False)["votes"]
        .sum()
        .sort_values("votes", ascending=True)
        .tail(8)
    )

    fig = px.bar(
        agg,
        x="votes",
        y="party",
        orientation="h",
        title="Election Results — Vote Share by Party",
        labels={"votes": "Total Votes", "party": "Party"},
        color="party",
        color_discrete_sequence=CHART_COLORS,
        text="votes",
    )
    fig.update_traces(texttemplate="%{text:,}", textposition="outside")
    _apply_chart_theme(fig, dark)
    st.plotly_chart(fig, use_container_width=True)


def render_locations_map(df: pd.DataFrame, dark: bool = False) -> None:
    if df.empty or "latitude" not in df.columns:
        st.warning("No location coordinates for selected filters.")
        return

    map_df = df.dropna(subset=["latitude", "longitude"]).copy()
    if map_df.empty:
        st.warning("Location data missing coordinates.")
        return

    fig = px.scatter_mapbox(
        map_df,
        lat="latitude",
        lon="longitude",
        hover_name="name",
        hover_data=["region", "address", "capacity", "status"],
        color="region",
        size="capacity",
        size_max=18,
        zoom=3,
        center={"lat": 39.0, "lon": -98.0},
        title="Polling Locations — Geographic Distribution",
        color_discrete_sequence=CHART_COLORS,
        mapbox_style="carto-positron" if not dark else "carto-darkmatter",
    )
    _apply_chart_theme(fig, dark)
    st.plotly_chart(fig, use_container_width=True)


def render_visualizations_page(
    turnout_df: pd.DataFrame,
    locations_df: pd.DataFrame,
    results_df: pd.DataFrame,
    dark: bool = False,
) -> None:
    st.markdown('<p class="section-header">Interactive Analytics</p>', unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        chart_region = st.selectbox(
            "Filter by Region",
            ["All"] + sorted(turnout_df["region"].unique().tolist()) if not turnout_df.empty else ["All"],
            key="viz_region",
        )
    with col2:
        chart_date = st.selectbox(
            "Filter by Date",
            ["All"] + sorted(turnout_df["date"].unique().tolist(), reverse=True) if not turnout_df.empty else ["All"],
            key="viz_date",
        )
    with col3:
        chart_type = st.selectbox(
            "Election Type",
            ["All"] + sorted(turnout_df["election_type"].unique().tolist()) if not turnout_df.empty else ["All"],
            key="viz_election_type",
        )

    def _filter(d: pd.DataFrame) -> pd.DataFrame:
        out = d.copy()
        if chart_region != "All":
            out = out[out["region"] == chart_region]
        if chart_date != "All":
            out = out[out["date"] == chart_date]
        if chart_type != "All":
            out = out[out["election_type"] == chart_type]
        return out

    t_df = _filter(turnout_df)
    l_df = _filter(locations_df)
    r_df = _filter(results_df)

    tab1, tab2, tab3 = st.tabs(["Turnout Trends", "Results Comparison", "Location Map"])

    with tab1:
        render_turnout_trend(t_df, dark)
    with tab2:
        render_results_comparison(r_df, dark)
    with tab3:
        render_locations_map(l_df, dark)
