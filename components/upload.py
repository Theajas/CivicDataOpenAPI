"""File upload and import UI."""

from __future__ import annotations

import streamlit as st

from utils.import_handler import (
    auto_map_columns,
    coerce_types,
    detect_dataset_type,
    init_upload_state,
    read_uploaded_file,
    validate_dataframe,
)


def render_import_page() -> None:
    init_upload_state()

    st.markdown('<p class="section-header">Import Election Data</p>', unsafe_allow_html=True)
    st.markdown(
        "Upload **CSV** or **Excel** files. The system auto-detects schema, maps columns, "
        "validates data quality, and merges records into your session."
    )

    uploaded = st.file_uploader(
        "Choose a file",
        type=["csv", "xlsx", "xls"],
        help="Supported formats: .csv, .xlsx",
    )

    if uploaded is None:
        st.info("Drag and drop a file or click Browse to begin.")
        _show_current_uploads()
        return

    df = read_uploaded_file(uploaded)
    if df is None or df.empty:
        st.error("Could not parse the uploaded file.")
        return

    st.success(f"Loaded **{uploaded.name}** — {len(df):,} rows × {len(df.columns)} columns")

    detected = detect_dataset_type(df.columns.tolist())
    dataset_options = ["turnout", "locations", "results"]
    default_idx = dataset_options.index(detected) if detected in dataset_options else 0

    col1, col2 = st.columns([2, 1])
    with col1:
        dataset_type = st.selectbox(
            "Dataset Type",
            dataset_options,
            index=default_idx,
            format_func=lambda x: x.title(),
            help="Auto-detected from column names" if detected else "Could not auto-detect — select manually",
        )
    with col2:
        if detected:
            st.markdown(f"**Auto-detected:** `{detected}`")

    mapped_df = auto_map_columns(df, dataset_type)

    st.markdown("#### Column Mapping Preview")
    mapping_cols = st.columns(2)
    with mapping_cols[0]:
        st.markdown("**Original columns**")
        st.code(", ".join(df.columns.tolist()))
    with mapping_cols[1]:
        st.markdown("**Mapped columns**")
        st.code(", ".join(mapped_df.columns.tolist()))

    st.markdown("#### Data Preview")
    st.dataframe(mapped_df.head(10), use_container_width=True, hide_index=True)

    report = validate_dataframe(mapped_df, dataset_type)

    st.markdown("#### Validation Report")
    vcol1, vcol2, vcol3 = st.columns(3)
    with vcol1:
        status = "✅ Passed" if report["valid"] else "❌ Failed"
        st.metric("Validation", status)
    with vcol2:
        st.metric("Rows", f"{report['row_count']:,}")
    with vcol3:
        st.metric("Missing Columns", len(report["missing_columns"]))

    if report["warnings"]:
        for w in report["warnings"]:
            st.warning(w)
    if report["errors"]:
        for e in report["errors"]:
            st.error(e)
    if report["type_issues"]:
        for t in report["type_issues"]:
            st.error(t)

    if report["missing_columns"]:
        st.error(f"Missing required columns: {', '.join(report['missing_columns'])}")

    if st.button("Confirm Import", type="primary", disabled=not report["valid"]):
        clean_df = coerce_types(mapped_df, dataset_type)
        st.session_state.uploaded_datasets[dataset_type] = clean_df
        st.success(f"Imported {len(clean_df):,} records into **{dataset_type.title()}** dataset.")
        st.balloons()

    _show_current_uploads()


def _show_current_uploads() -> None:
    st.markdown("---")
    st.markdown("#### Session Uploads")
    uploads = st.session_state.get("uploaded_datasets", {})
    cols = st.columns(3)
    for i, (key, df) in enumerate(uploads.items()):
        with cols[i]:
            count = len(df) if df is not None and not df.empty else 0
            st.markdown(
                f'<div class="metric-card"><div class="label">{key.title()}</div>'
                f'<div class="value">{count:,}</div></div>',
                unsafe_allow_html=True,
            )
            if count > 0 and st.button(f"Clear {key}", key=f"clear_{key}"):
                st.session_state.uploaded_datasets[key] = None
                st.rerun()
