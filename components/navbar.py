"""Top navbar component."""

from __future__ import annotations

import base64
from datetime import datetime

import streamlit as st

from utils.api_client import check_api_health


def _logo_src() -> str:
    logo = st.session_state.get("custom_logo")
    if logo:
        if logo[:4] == b"<svg" or logo[:5] == b"<?xml":
            b64 = base64.b64encode(logo).decode()
            return f"data:image/svg+xml;base64,{b64}"
        b64 = base64.b64encode(logo).decode()
        return f"data:image/png;base64,{b64}"
    from pathlib import Path
    default = Path(__file__).parent.parent / "assets" / "logo.svg"
    if default.exists():
        b64 = base64.b64encode(default.read_bytes()).decode()
        return f"data:image/svg+xml;base64,{b64}"
    return ""


def render_navbar() -> None:
    api_online = check_api_health()
    badge_class = "online" if api_online else "offline"
    badge_text = "API Online" if api_online else "Mock Data Mode"
    logo = _logo_src()
    logo_html = f'<img class="civic-navbar-logo" src="{logo}" />' if logo else ""

    st.markdown(
        f"""
        <div class="civic-navbar">
            <div style="display:flex;align-items:center;gap:1rem;">
                {logo_html}
                <div>
                    <h1>Civic Data Open API Dashboard</h1>
                    <p>Election intelligence for researchers, journalists &amp; analysts</p>
                </div>
            </div>
            <div style="text-align:right;">
                <span class="api-badge {badge_class}">{badge_text}</span>
                <p style="color:rgba(255,255,255,0.7);font-size:0.75rem;margin:0.35rem 0 0 0;">
                    {datetime.now().strftime("%B %d, %Y")}
                </p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
