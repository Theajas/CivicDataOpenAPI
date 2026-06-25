"""Sidebar navigation and branding."""

from __future__ import annotations

import base64
from pathlib import Path

import streamlit as st

from utils.auth import logout


def _get_logo_bytes() -> bytes | None:
    if st.session_state.get("custom_logo"):
        return st.session_state.custom_logo
    default = Path(__file__).parent.parent / "assets" / "logo.svg"
    if default.exists():
        return default.read_bytes()
    return None


def render_sidebar() -> str:
    """Render sidebar and return selected page key."""
    logo_bytes = _get_logo_bytes()
    if logo_bytes:
        try:
            if logo_bytes[:4] == b"<svg" or logo_bytes[:5] == b"<?xml":
                b64 = base64.b64encode(logo_bytes).decode()
                st.sidebar.markdown(
                    f'<div class="sidebar-brand"><img src="data:image/svg+xml;base64,{b64}" /><h2>CAP AI</h2>'
                    f'<span>Civic Data Platform</span></div>',
                    unsafe_allow_html=True,
                )
            else:
                st.sidebar.image(logo_bytes, width=80)
                st.sidebar.markdown(
                    '<div class="sidebar-brand"><h2>CAP AI</h2><span>Civic Data Platform</span></div>',
                    unsafe_allow_html=True,
                )
        except Exception:
            st.sidebar.markdown("### CAP AI\n*Civic Data Platform*")
    else:
        st.sidebar.markdown("### CAP AI\n*Civic Data Platform*")

    st.sidebar.markdown("---")

    page = st.sidebar.radio(
        "Navigation",
        options=[
            "Overview",
            "Data Explorer",
            "Visualizations",
            "Data Import",
            "API Docs",
        ],
        label_visibility="collapsed",
    )

    st.sidebar.markdown("---")

    # Logo upload
    st.sidebar.markdown("**Brand Settings**")
    uploaded_logo = st.sidebar.file_uploader(
        "Upload logo",
        type=["png", "jpg", "jpeg", "svg"],
        help="Logo appears in navbar and sidebar",
        key="logo_uploader",
    )
    if uploaded_logo:
        st.session_state.custom_logo = uploaded_logo.read()
        st.sidebar.success("Logo updated!")

    # Theme toggle
    dark = st.sidebar.toggle("Dark mode", value=st.session_state.get("dark_mode", False))
    st.session_state.dark_mode = dark

    st.sidebar.markdown("---")

    if st.session_state.get("username"):
        st.sidebar.markdown(f"**Signed in as** `{st.session_state.username}`")
    if st.sidebar.button("Sign Out", use_container_width=True):
        logout()
        st.rerun()

    return page
