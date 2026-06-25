"""Login page component."""

from __future__ import annotations

import base64
from pathlib import Path

import streamlit as st

from utils.auth import authenticate


def _logo_base64() -> str:
    logo_path = Path(__file__).parent.parent / "assets" / "logo.svg"
    if logo_path.exists():
        return base64.b64encode(logo_path.read_bytes()).decode()
    return ""


def render_login_page() -> None:
    logo_b64 = _logo_base64()
    logo_html = (
        f'<img src="data:image/svg+xml;base64,{logo_b64}" width="90" style="display:block;margin:0 auto 1rem;" />'
        if logo_b64
        else ""
    )

    st.markdown(
        f"""
        <div class="login-card">
            {logo_html}
            <h2>Civic Data Open API</h2>
            <p class="subtitle">Sign in to access election data dashboards</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns([1, 1.2, 1])
    with col2:
        with st.form("login_form"):
            username = st.text_input("Username", placeholder="admin")
            password = st.text_input("Password", type="password", placeholder="••••••••")
            submitted = st.form_submit_button("Sign In", use_container_width=True)

            if submitted:
                if authenticate(username, password):
                    st.success("Welcome back!")
                    st.rerun()
                else:
                    st.error("Invalid credentials. Try admin / civic2024")

        st.caption("Demo: admin / civic2024 · researcher / data123 · journalist / press456")
