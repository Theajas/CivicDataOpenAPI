"""CSV / Excel import with schema detection and validation."""

from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st

# Expected schemas per dataset type
SCHEMAS: dict[str, dict[str, str]] = {
    "turnout": {
        "region": "string",
        "date": "date",
        "election_type": "string",
        "registered_voters": "int",
        "votes_cast": "int",
        "turnout_rate": "float",
    },
    "locations": {
        "region": "string",
        "name": "string",
        "address": "string",
        "latitude": "float",
        "longitude": "float",
        "capacity": "int",
        "status": "string",
    },
    "results": {
        "region": "string",
        "date": "date",
        "election_type": "string",
        "contest": "string",
        "party": "string",
        "candidate": "string",
        "votes": "int",
        "vote_share": "float",
    },
}

# Fuzzy column mapping aliases
COLUMN_ALIASES: dict[str, list[str]] = {
    "region": ["region", "state", "area", "jurisdiction"],
    "date": ["date", "election_date", "election date", "year"],
    "election_type": ["election_type", "type", "election type", "election"],
    "registered_voters": ["registered_voters", "registered", "reg voters"],
    "votes_cast": ["votes_cast", "votes", "total_votes", "ballots_cast"],
    "turnout_rate": ["turnout_rate", "turnout", "turnout_pct", "turnout %"],
    "name": ["name", "location_name", "polling_place", "site"],
    "address": ["address", "street", "location_address"],
    "latitude": ["latitude", "lat", "y"],
    "longitude": ["longitude", "lon", "lng", "x"],
    "capacity": ["capacity", "max_capacity", "voters_capacity"],
    "status": ["status", "location_status", "active"],
    "contest": ["contest", "race", "office", "position"],
    "party": ["party", "party_name", "affiliation"],
    "candidate": ["candidate", "candidate_name", "name"],
    "votes": ["votes", "vote_count", "total"],
    "vote_share": ["vote_share", "share", "percent", "pct"],
}


def detect_dataset_type(columns: list[str]) -> str | None:
    """Infer dataset type from column names."""
    normalized = {c.lower().strip().replace(" ", "_") for c in columns}
    scores = {}
    for dtype, schema in SCHEMAS.items():
        matches = sum(
            1 for field in schema
            if any(alias.replace(" ", "_") in normalized for alias in COLUMN_ALIASES.get(field, [field]))
        )
        scores[dtype] = matches / len(schema)
    best = max(scores, key=scores.get)
    return best if scores[best] >= 0.4 else None


def auto_map_columns(df: pd.DataFrame, dataset_type: str) -> pd.DataFrame:
    """Map uploaded columns to standard schema fields."""
    schema = SCHEMAS.get(dataset_type, {})
    rename_map: dict[str, str] = {}
    col_lower = {c.lower().strip(): c for c in df.columns}

    for target_field in schema:
        for alias in COLUMN_ALIASES.get(target_field, [target_field]):
            key = alias.lower().strip()
            if key in col_lower:
                rename_map[col_lower[key]] = target_field
                break

    return df.rename(columns=rename_map)


def validate_dataframe(df: pd.DataFrame, dataset_type: str) -> dict[str, Any]:
    """Validate uploaded data and return a report."""
    schema = SCHEMAS.get(dataset_type, {})
    report: dict[str, Any] = {
        "valid": True,
        "errors": [],
        "warnings": [],
        "missing_columns": [],
        "missing_values": {},
        "type_issues": [],
        "row_count": len(df),
    }

    for col, expected in schema.items():
        if col not in df.columns:
            report["missing_columns"].append(col)
            report["valid"] = False
            continue

        null_count = int(df[col].isna().sum())
        if null_count > 0:
            report["missing_values"][col] = null_count
            pct = null_count / max(len(df), 1) * 100
            if pct > 20:
                report["errors"].append(f"{col}: {null_count} missing values ({pct:.1f}%)")
                report["valid"] = False
            else:
                report["warnings"].append(f"{col}: {null_count} missing values ({pct:.1f}%)")

        if expected == "int":
            try:
                pd.to_numeric(df[col], errors="raise").astype("Int64")
            except (ValueError, TypeError):
                report["type_issues"].append(f"{col}: expected integer")
                report["valid"] = False
        elif expected == "float":
            try:
                pd.to_numeric(df[col], errors="raise")
            except (ValueError, TypeError):
                report["type_issues"].append(f"{col}: expected numeric")
                report["valid"] = False

    return report


def coerce_types(df: pd.DataFrame, dataset_type: str) -> pd.DataFrame:
    """Coerce dataframe columns to expected types."""
    schema = SCHEMAS.get(dataset_type, {})
    out = df.copy()
    for col, expected in schema.items():
        if col not in out.columns:
            continue
        if expected == "int":
            out[col] = pd.to_numeric(out[col], errors="coerce").astype("Int64")
        elif expected == "float":
            out[col] = pd.to_numeric(out[col], errors="coerce")
        elif expected == "date":
            out[col] = pd.to_datetime(out[col], errors="coerce").dt.strftime("%Y-%m-%d")
        else:
            out[col] = out[col].astype(str)
    return out


def read_uploaded_file(uploaded_file) -> pd.DataFrame | None:
    """Read CSV or Excel file from Streamlit uploader."""
    if uploaded_file is None:
        return None
    name = uploaded_file.name.lower()
    try:
        if name.endswith(".csv"):
            return pd.read_csv(uploaded_file)
        if name.endswith(".xlsx") or name.endswith(".xls"):
            return pd.read_excel(uploaded_file)
    except Exception as exc:
        st.error(f"Failed to read file: {exc}")
    return None


def init_upload_state() -> None:
    if "uploaded_datasets" not in st.session_state:
        st.session_state.uploaded_datasets = {
            "turnout": None,
            "locations": None,
            "results": None,
        }
