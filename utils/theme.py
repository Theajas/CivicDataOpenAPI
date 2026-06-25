"""Theme constants and dynamic CSS generation."""

from __future__ import annotations

# CAP AI brand palette
THEME = {
    "primary": "#1E4D92",
    "primary_dark": "#153A6E",
    "accent": "#99E1FF",
    "accent_light": "#C8EEFF",
    "surface": "#FFFFFF",
    "surface_alt": "#F0F7FC",
    "text": "#1A2B4A",
    "text_muted": "#5A6B85",
    "success": "#10B981",
    "warning": "#F59E0B",
    "danger": "#EF4444",
    "border": "rgba(30, 77, 146, 0.12)",
    "gradient": "linear-gradient(135deg, #1E4D92 0%, #2E6BB5 50%, #99E1FF 100%)",
}

DARK_THEME = {
    **THEME,
    "surface": "#0F172A",
    "surface_alt": "#1E293B",
    "text": "#E2E8F0",
    "text_muted": "#94A3B8",
    "border": "rgba(153, 225, 255, 0.15)",
    "gradient": "linear-gradient(135deg, #0F172A 0%, #1E4D92 50%, #2E6BB5 100%)",
}


def get_active_theme(dark_mode: bool = False) -> dict[str, str]:
    return DARK_THEME if dark_mode else THEME


def build_css(theme: dict[str, str]) -> str:
    """Return injected CSS for premium SaaS dashboard styling."""
    return f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }}

    .stApp {{
        background: {theme["surface_alt"]};
        color: {theme["text"]};
    }}

    /* Hide default Streamlit chrome */
    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}
    header[data-testid="stHeader"] {{
        background: transparent;
        border: none;
    }}

    /* Sidebar glass effect */
    section[data-testid="stSidebar"] {{
        background: linear-gradient(180deg, {theme["surface"]} 0%, {theme["surface_alt"]} 100%);
        border-right: 1px solid {theme["border"]};
        box-shadow: 4px 0 24px rgba(30, 77, 146, 0.06);
    }}
    section[data-testid="stSidebar"] > div {{
        padding-top: 1rem;
    }}

    /* Navbar */
    .civic-navbar {{
        background: {theme["gradient"]};
        border-radius: 16px;
        padding: 1.25rem 1.75rem;
        margin-bottom: 1.5rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
        box-shadow: 0 8px 32px rgba(30, 77, 146, 0.25);
        animation: fadeSlideDown 0.6s ease-out;
    }}
    .civic-navbar h1 {{
        color: white;
        font-size: 1.5rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.02em;
    }}
    .civic-navbar p {{
        color: rgba(255,255,255,0.85);
        margin: 0.15rem 0 0 0;
        font-size: 0.875rem;
    }}
    .civic-navbar-logo {{
        width: 52px;
        height: 52px;
        border-radius: 12px;
        background: rgba(255,255,255,0.95);
        padding: 4px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }}

    /* KPI metric cards */
    .metric-card {{
        background: {theme["surface"]};
        border: 1px solid {theme["border"]};
        border-radius: 16px;
        padding: 1.25rem 1.5rem;
        box-shadow: 0 4px 20px rgba(30, 77, 146, 0.06);
        transition: transform 0.25s ease, box-shadow 0.25s ease;
        animation: fadeSlideUp 0.5s ease-out backwards;
        height: 100%;
    }}
    .metric-card:hover {{
        transform: translateY(-3px);
        box-shadow: 0 12px 32px rgba(30, 77, 146, 0.12);
    }}
    .metric-card .label {{
        color: {theme["text_muted"]};
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-bottom: 0.35rem;
    }}
    .metric-card .value {{
        color: {theme["primary"]};
        font-size: 1.75rem;
        font-weight: 800;
        line-height: 1.1;
    }}
    .metric-card .delta {{
        font-size: 0.8rem;
        font-weight: 600;
        margin-top: 0.35rem;
    }}
    .delta-up {{ color: {theme["success"]}; }}
    .delta-down {{ color: {theme["danger"]}; }}

    /* Glass cards */
    .glass-card {{
        background: rgba(255, 255, 255, 0.75);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid {theme["border"]};
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        box-shadow: 0 4px 24px rgba(30, 77, 146, 0.08);
        animation: fadeSlideUp 0.6s ease-out backwards;
    }}

    /* Section headers */
    .section-header {{
        font-size: 1.125rem;
        font-weight: 700;
        color: {theme["primary"]};
        margin: 0 0 0.75rem 0;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }}
    .section-header::before {{
        content: '';
        width: 4px;
        height: 1.25rem;
        background: {theme["gradient"]};
        border-radius: 2px;
    }}

    /* Sidebar branding */
    .sidebar-brand {{
        text-align: center;
        padding: 0.5rem 0 1.25rem 0;
        border-bottom: 1px solid {theme["border"]};
        margin-bottom: 1rem;
    }}
    .sidebar-brand img {{
        width: 80px;
        height: 80px;
        border-radius: 16px;
        margin-bottom: 0.5rem;
    }}
    .sidebar-brand h2 {{
        color: {theme["primary"]};
        font-size: 1.1rem;
        font-weight: 800;
        margin: 0;
    }}
    .sidebar-brand span {{
        color: {theme["text_muted"]};
        font-size: 0.75rem;
    }}

    /* Nav pills in sidebar */
    div[data-testid="stRadio"] > div {{
        gap: 0.35rem;
    }}
    div[data-testid="stRadio"] label {{
        background: {theme["surface"]};
        border: 1px solid {theme["border"]};
        border-radius: 10px;
        padding: 0.6rem 0.85rem !important;
        font-weight: 500;
        transition: all 0.2s ease;
    }}
    div[data-testid="stRadio"] label:hover {{
        border-color: {theme["primary"]};
        background: {theme["accent_light"]}33;
    }}

    /* Tabs styling */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 8px;
        background: transparent;
        border-bottom: 2px solid {theme["border"]};
    }}
    .stTabs [data-baseweb="tab"] {{
        background: transparent;
        border-radius: 8px 8px 0 0;
        padding: 0.75rem 1.25rem;
        font-weight: 600;
        color: {theme["text_muted"]};
    }}
    .stTabs [aria-selected="true"] {{
        background: {theme["surface"]};
        color: {theme["primary"]} !important;
        border-bottom: 3px solid {theme["primary"]};
    }}

    /* Buttons */
    .stButton > button {{
        background: {theme["gradient"]};
        color: white;
        border: none;
        border-radius: 10px;
        font-weight: 600;
        padding: 0.5rem 1.25rem;
        transition: transform 0.2s, box-shadow 0.2s;
    }}
    .stButton > button:hover {{
        transform: translateY(-1px);
        box-shadow: 0 6px 20px rgba(30, 77, 146, 0.3);
        color: white;
        border: none;
    }}

    /* Download button */
    .stDownloadButton > button {{
        background: {theme["surface"]};
        color: {theme["primary"]};
        border: 2px solid {theme["primary"]};
        border-radius: 10px;
        font-weight: 600;
    }}
    .stDownloadButton > button:hover {{
        background: {theme["primary"]};
        color: white;
    }}

    /* Login card */
    .login-card {{
        max-width: 420px;
        margin: 4rem auto;
        background: {theme["surface"]};
        border-radius: 20px;
        padding: 2.5rem;
        box-shadow: 0 20px 60px rgba(30, 77, 146, 0.15);
        border: 1px solid {theme["border"]};
        animation: fadeSlideUp 0.7s ease-out;
    }}
    .login-card h2 {{
        color: {theme["primary"]};
        text-align: center;
        margin-bottom: 0.25rem;
    }}
    .login-card .subtitle {{
        text-align: center;
        color: {theme["text_muted"]};
        margin-bottom: 1.5rem;
        font-size: 0.9rem;
    }}

    /* API status badge */
    .api-badge {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
    }}
    .api-badge.online {{
        background: rgba(16, 185, 129, 0.15);
        color: {theme["success"]};
    }}
    .api-badge.offline {{
        background: rgba(245, 158, 11, 0.15);
        color: {theme["warning"]};
    }}
    .api-badge::before {{
        content: '';
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: currentColor;
    }}

    /* Animations */
    @keyframes fadeSlideUp {{
        from {{ opacity: 0; transform: translateY(16px); }}
        to {{ opacity: 1; transform: translateY(0); }}
    }}
    @keyframes fadeSlideDown {{
        from {{ opacity: 0; transform: translateY(-12px); }}
        to {{ opacity: 1; transform: translateY(0); }}
    }}

    /* AgGrid container */
    .ag-theme-streamlit {{
        --ag-border-color: {theme["border"]};
        --ag-header-background-color: {theme["surface_alt"]};
        --ag-odd-row-background-color: {theme["surface"]};
        border-radius: 12px;
        overflow: hidden;
    }}

    /* Filter bar */
    .filter-bar {{
        background: {theme["surface"]};
        border: 1px solid {theme["border"]};
        border-radius: 12px;
        padding: 1rem 1.25rem;
        margin-bottom: 1rem;
    }}
    </style>
    """
