"""Simple session-based authentication."""

from __future__ import annotations

import streamlit as st

# Demo credentials — replace with env vars / OAuth in production
VALID_USERS = {
    "admin": "civic2024",
    "researcher": "data123",
    "journalist": "press456",
}


def init_auth_state() -> None:
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False
    if "username" not in st.session_state:
        st.session_state.username = None


def authenticate(username: str, password: str) -> bool:
    if VALID_USERS.get(username) == password:
        st.session_state.authenticated = True
        st.session_state.username = username
        return True
    return False


def logout() -> None:
    st.session_state.authenticated = False
    st.session_state.username = None


def require_auth() -> bool:
    init_auth_state()
    return st.session_state.authenticated
