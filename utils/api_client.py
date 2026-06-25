"""API client with FastAPI integration and local fallback."""

from __future__ import annotations

from typing import Any, Optional

import httpx
import pandas as pd
import streamlit as st

from api.mock_data import get_all_datasets

API_BASE_URL = "http://127.0.0.1:8000"
REQUEST_TIMEOUT = 3.0


@st.cache_data(ttl=300, show_spinner=False)
def _load_local_dataset(endpoint: str) -> pd.DataFrame:
    return get_all_datasets()[endpoint].copy()


@st.cache_data(ttl=60, show_spinner=False)
def check_api_health() -> bool:
    try:
        with httpx.Client(timeout=REQUEST_TIMEOUT) as client:
            resp = client.get(f"{API_BASE_URL}/health")
            return resp.status_code == 200
    except (httpx.HTTPError, httpx.TimeoutException):
        return False


def fetch_data(
    endpoint: str,
    region: Optional[str] = None,
    date: Optional[str] = None,
    election_type: Optional[str] = None,
) -> tuple[pd.DataFrame, str]:
    """
    Fetch civic data from FastAPI or fall back to local mock data.

    Returns (dataframe, source_label).
    """
    params: dict[str, str] = {}
    if region and region != "All":
        params["region"] = region
    if date and date != "All":
        params["date"] = date
    if election_type and election_type != "All":
        params["election_type"] = election_type

    if check_api_health():
        try:
            with httpx.Client(timeout=REQUEST_TIMEOUT) as client:
                resp = client.get(f"{API_BASE_URL}/{endpoint}", params=params)
                resp.raise_for_status()
                payload: dict[str, Any] = resp.json()
                df = pd.DataFrame(payload.get("data", []))
                return df, "Live API"
        except (httpx.HTTPError, httpx.TimeoutException, ValueError):
            pass

    df = _load_local_dataset(endpoint)
    df = _apply_local_filters(df, region, date, election_type)
    return df, "Local Mock"


def _apply_local_filters(
    df: pd.DataFrame,
    region: Optional[str],
    date: Optional[str],
    election_type: Optional[str],
) -> pd.DataFrame:
    out = df.copy()
    if region and region != "All":
        out = out[out["region"] == region]
    if date and date != "All":
        out = out[out["date"] == date]
    if election_type and election_type != "All":
        out = out[out["election_type"] == election_type]
    return out


@st.cache_data(ttl=300, show_spinner=False)
def get_filter_options(endpoint: str) -> dict[str, list[str]]:
    df = _load_local_dataset(endpoint)
    return {
        "regions": ["All"] + sorted(df["region"].unique().tolist()),
        "dates": ["All"] + sorted(df["date"].unique().tolist(), reverse=True),
        "election_types": ["All"] + sorted(df["election_type"].unique().tolist()),
    }


def merge_uploaded_data(
    base: pd.DataFrame,
    uploaded: Optional[pd.DataFrame],
    dataset_key: str,
) -> pd.DataFrame:
    """Merge session-uploaded data with API/mock base data."""
    if uploaded is None or uploaded.empty:
        return base
    if dataset_key not in st.session_state.get("uploaded_datasets", {}):
        return base
    upload_df = st.session_state.uploaded_datasets[dataset_key]
    if upload_df is None or upload_df.empty:
        return base
    combined = pd.concat([base, upload_df], ignore_index=True)
    return combined.drop_duplicates()
