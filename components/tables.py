"""Interactive AgGrid data tables."""

from __future__ import annotations

import pandas as pd
import streamlit as st
from st_aggrid import AgGrid, DataReturnMode, GridOptionsBuilder, GridUpdateMode, JsCode

from utils.theme import THEME


def _build_grid_options(df: pd.DataFrame, height: int = 420) -> dict:
    gb = GridOptionsBuilder.from_dataframe(df)
    gb.configure_default_column(
        filterable=True,
        sortable=True,
        resizable=True,
        editable=False,
        floatingFilter=True,
        minWidth=100,
    )
    gb.configure_pagination(enabled=True, paginationPageSize=15)
    gb.configure_selection(selection_mode="multiple", use_checkbox=True)
    gb.configure_grid_options(domLayout="normal")

    # Highlight numeric columns
    for col in df.select_dtypes(include=["float", "int"]).columns:
        gb.configure_column(col, type=["numericColumn", "numberColumnFilter"])

    if "turnout_rate" in df.columns:
        success = THEME["success"]
        danger = THEME["danger"]
        primary = THEME["primary"]
        gb.configure_column(
            "turnout_rate",
            cellStyle=JsCode(
                f"""
                function(params) {{
                    if (params.value >= 65) return {{'color': '{success}', 'fontWeight': '600'}};
                    if (params.value < 45) return {{'color': '{danger}', 'fontWeight': '600'}};
                    return {{'color': '{primary}'}};
                }}
                """
            ),
        )

    if "winner" in df.columns:
        gb.configure_column(
            "winner",
            cellRenderer=JsCode(
                """
                function(params) {
                    if (params.value === true) return '✅ Winner';
                    return '';
                }
                """
            ),
        )

    if "status" in df.columns:
        success = THEME["success"]
        muted = THEME["text_muted"]
        gb.configure_column(
            "status",
            cellStyle=JsCode(
                f"""
                function(params) {{
                    if (params.value === 'Active') return {{'color': '{success}', 'fontWeight': '600'}};
                    return {{'color': '{muted}'}};
                }}
                """
            ),
        )

    return gb.build()


def render_interactive_table(
    df: pd.DataFrame,
    key: str,
    height: int = 420,
) -> pd.DataFrame:
    """Render AgGrid table and return filtered/selected view for download."""
    if df.empty:
        st.info("No data available for the current filters.")
        return df

    st.markdown(f"**{len(df):,} records** — sort, filter, search, and customize columns")

    grid_response = AgGrid(
        df,
        gridOptions=_build_grid_options(df, height),
        height=height,
        data_return_mode=DataReturnMode.FILTERED_AND_SORTED,
        update_mode=GridUpdateMode.MODEL_CHANGED,
        fit_columns_on_grid_load=True,
        enable_enterprise_modules=False,
        allow_unsafe_jscode=True,
        theme="streamlit",
        key=key,
    )

    filtered_df = pd.DataFrame(grid_response["data"])
    return filtered_df


def render_data_tabs(
    turnout_df: pd.DataFrame,
    locations_df: pd.DataFrame,
    results_df: pd.DataFrame,
) -> dict[str, pd.DataFrame]:
    """Render tabbed data explorer and return filtered dataframes."""
    tab1, tab2, tab3 = st.tabs(["Turnout Data", "Locations", "Results"])

    filtered = {}
    with tab1:
        st.markdown('<p class="section-header">Voter Turnout Records</p>', unsafe_allow_html=True)
        filtered["turnout"] = render_interactive_table(turnout_df, key="grid_turnout", height=450)

    with tab2:
        st.markdown('<p class="section-header">Polling Locations</p>', unsafe_allow_html=True)
        filtered["locations"] = render_interactive_table(locations_df, key="grid_locations", height=450)

    with tab3:
        st.markdown('<p class="section-header">Election Results</p>', unsafe_allow_html=True)
        filtered["results"] = render_interactive_table(results_df, key="grid_results", height=450)

    return filtered
