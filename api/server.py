"""
Civic Data Open API — FastAPI server.

Run separately:
    uvicorn api.server:app --reload --port 8000
"""

from __future__ import annotations

from typing import Optional

import pandas as pd
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware

from api.mock_data import get_all_datasets

app = FastAPI(
    title="Civic Data Open API",
    description="Open endpoints for election turnout, polling locations, and results.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_DATASETS = get_all_datasets()


def _filter_df(
    df: pd.DataFrame,
    region: Optional[str] = None,
    date: Optional[str] = None,
    election_type: Optional[str] = None,
) -> pd.DataFrame:
    """Apply standard civic data filters."""
    out = df.copy()
    if region and region != "All":
        out = out[out["region"] == region]
    if date and date != "All":
        out = out[out["date"] == date]
    if election_type and election_type != "All":
        out = out[out["election_type"] == election_type]
    return out


@app.get("/")
def root():
    return {
        "name": "Civic Data Open API",
        "endpoints": ["/turnout", "/locations", "/results", "/health"],
        "filters": ["region", "date", "election_type"],
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/turnout")
def get_turnout(
    region: Optional[str] = Query(None),
    date: Optional[str] = Query(None),
    election_type: Optional[str] = Query(None),
):
    df = _filter_df(_DATASETS["turnout"], region, date, election_type)
    return {"count": len(df), "data": df.to_dict(orient="records")}


@app.get("/locations")
def get_locations(
    region: Optional[str] = Query(None),
    date: Optional[str] = Query(None),
    election_type: Optional[str] = Query(None),
):
    df = _filter_df(_DATASETS["locations"], region, date, election_type)
    return {"count": len(df), "data": df.to_dict(orient="records")}


@app.get("/results")
def get_results(
    region: Optional[str] = Query(None),
    date: Optional[str] = Query(None),
    election_type: Optional[str] = Query(None),
):
    df = _filter_df(_DATASETS["results"], region, date, election_type)
    return {"count": len(df), "data": df.to_dict(orient="records")}


@app.get("/meta/filters")
def get_filter_options():
    """Return available filter values per dataset."""
    meta = {}
    for name, df in _DATASETS.items():
        meta[name] = {
            "regions": sorted(df["region"].unique().tolist()),
            "dates": sorted(df["date"].unique().tolist()),
            "election_types": sorted(df["election_type"].unique().tolist()),
        }
    return meta
