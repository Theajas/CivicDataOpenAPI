"""
Civic Data Open API Dashboard
Production-ready Streamlit application for election data exploration.

Run:
    streamlit run app.py

Optional API server:
    uvicorn api.server:app --reload --port 8000
"""

from __future__ import annotations

import streamlit as st

from components.auth_ui import render_login_page
from components.charts import render_visualizations_page
from components.metrics import render_kpi_dashboard
from components.navbar import render_navbar
from components.sidebar import render_sidebar
from components.tables import render_data_tabs
from components.upload import render_import_page
from utils.api_client import fetch_data, merge_uploaded_data
from utils.auth import init_auth_state, require_auth
from utils.import_handler import init_upload_state
from utils.theme import build_css, get_active_theme

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Civic Data Open API Dashboard",
    page_icon="🗳️",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_auth_state()
init_upload_state()


def render_filters(endpoint: str) -> tuple[str, str, str]:
    """Global filter bar for region, date, and election type."""
    from utils.api_client import get_filter_options

    opts = get_filter_options(endpoint)
    st.markdown('<div class="filter-bar">', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns([2, 2, 2, 1])
    with c1:
        region = st.selectbox("Region", opts["regions"], key=f"filter_region_{endpoint}")
    with c2:
        date = st.selectbox("Date", opts["dates"], key=f"filter_date_{endpoint}")
    with c3:
        election_type = st.selectbox("Election Type", opts["election_types"], key=f"filter_type_{endpoint}")
    with c4:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Reset Filters", key=f"reset_{endpoint}"):
            for k in [f"filter_region_{endpoint}", f"filter_date_{endpoint}", f"filter_type_{endpoint}"]:
                if k in st.session_state:
                    del st.session_state[k]
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)
    return region, date, election_type


def load_all_data(region: str, date: str, election_type: str):
    """Fetch all three datasets with shared filters."""
    turnout, src_t = fetch_data("turnout", region, date, election_type)
    locations, src_l = fetch_data("locations", region, date, election_type)
    results, src_r = fetch_data("results", region, date, election_type)

    turnout = merge_uploaded_data(turnout, None, "turnout")
    locations = merge_uploaded_data(locations, None, "locations")
    results = merge_uploaded_data(results, None, "results")

    source = src_t if src_t == "Live API" else "Local Mock"
    return turnout, locations, results, source


def render_overview(turnout, locations, results, source: str) -> None:
    st.markdown(
        f'<p class="section-header">Platform Overview</p>',
        unsafe_allow_html=True,
    )
    render_kpi_dashboard(turnout, locations, results)

    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            '<div class="glass-card">'
            "<h4 style='color:#1E4D92;margin-top:0;'>About This Platform</h4>"
            "<p style='color:#5A6B85;line-height:1.6;'>"
            "The Civic Data Open API Dashboard empowers researchers, journalists, and analysts "
            "to explore voter turnout, polling locations, and election results through "
            "interactive tables, visual analytics, and standardized open data endpoints."
            "</p></div>",
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            f'<div class="glass-card">'
            f"<h4 style='color:#1E4D92;margin-top:0;'>Data Source</h4>"
            f"<p style='color:#5A6B85;'>Currently running in <strong>{source}</strong> mode.</p>"
            f"<p style='color:#5A6B85;font-size:0.85rem;'>"
            f"Start the FastAPI server with:<br>"
            f"<code>uvicorn api.server:app --reload --port 8000</code>"
            f"</p></div>",
            unsafe_allow_html=True,
        )

    # Quick preview charts
    from components.charts import render_turnout_trend, render_results_comparison

    st.markdown('<p class="section-header">Quick Insights</p>', unsafe_allow_html=True)
    qc1, qc2 = st.columns(2)
    dark = st.session_state.get("dark_mode", False)
    with qc1:
        render_turnout_trend(turnout.head(200) if len(turnout) > 200 else turnout, dark)
    with qc2:
        render_results_comparison(results, dark)


def render_data_explorer(turnout, locations, results) -> None:
    st.markdown('<p class="section-header">Data Explorer</p>', unsafe_allow_html=True)
    filtered = render_data_tabs(turnout, locations, results)

    st.markdown("---")
    st.markdown("**Export Filtered Data**")
    dl1, dl2, dl3 = st.columns(3)
    for col, (key, label) in zip(
        [dl1, dl2, dl3],
        [("turnout", "Turnout"), ("locations", "Locations"), ("results", "Results")],
    ):
        with col:
            df = filtered.get(key)
            if df is not None and not df.empty:
                st.download_button(
                    f"Download {label} CSV",
                    data=df.to_csv(index=False),
                    file_name=f"civic_{key}_export.csv",
                    mime="text/csv",
                    use_container_width=True,
                )


def render_api_docs() -> None:
    st.markdown('<p class="section-header">Civic Data Open API</p>', unsafe_allow_html=True)

    st.markdown(
        """
        ### Standardized Endpoints

        | Endpoint | Description | Filters |
        |----------|-------------|---------|
        | `GET /turnout` | Voter turnout records | `region`, `date`, `election_type` |
        | `GET /locations` | Polling location data | `region`, `date`, `election_type` |
        | `GET /results` | Election results by contest | `region`, `date`, `election_type` |
        | `GET /meta/filters` | Available filter values | — |
        | `GET /health` | API health check | — |
        """
    )

    st.code(
        """
# Example requests
curl "http://localhost:8000/turnout?region=California&election_type=General"
curl "http://localhost:8000/locations?region=Texas"
curl "http://localhost:8000/results?date=2024-11-05"
        """,
        language="bash",
    )

    st.markdown("### Response Format")
    st.code(
        """
{
  "count": 42,
  "data": [
    {
      "region": "California",
      "date": "2024-11-05",
      "election_type": "General",
      "turnout_rate": 67.3,
      ...
    }
  ]
}
        """,
        language="json",
    )

    st.info("Start the API server: `uvicorn api.server:app --reload --port 8000`")


def main() -> None:
    dark = st.session_state.get("dark_mode", False)
    theme = get_active_theme(dark)
    st.markdown(build_css(theme), unsafe_allow_html=True)

    if not require_auth():
        render_login_page()
        return

    page = render_sidebar()
    render_navbar()

    region, date, election_type = render_filters("turnout")
    turnout, locations, results, source = load_all_data(region, date, election_type)

    if page == "Overview":
        render_overview(turnout, locations, results, source)
    elif page == "Data Explorer":
        render_data_explorer(turnout, locations, results)
    elif page == "Visualizations":
        render_visualizations_page(turnout, locations, results, dark)
    elif page == "Data Import":
        render_import_page()
    elif page == "API Docs":
        render_api_docs()


if __name__ == "__main__":
    main()
