# Civic Data Open API Dashboard

A production-ready civic-tech platform for exploring election-related data — voter turnout, polling locations, and election results.

![CAP AI Brand](assets/logo.svg)

## Features

- **Open API** — FastAPI endpoints for `/turnout`, `/locations`, `/results` with region/date/election-type filters
- **Interactive Tables** — Streamlit AgGrid with sorting, filtering, pagination, search, and column customization
- **Visualizations** — Plotly charts: turnout trends, results comparison, geographic location map
- **Data Import** — Upload CSV/Excel with auto schema detection, validation, and session storage
- **Premium UI** — Glassmorphism SaaS design with CAP AI brand colors, KPI cards, sidebar navigation
- **Authentication** — Simple login (demo accounts included)
- **Export** — Download filtered data as CSV
- **Dark/Light Mode** — Toggle in sidebar

## Quick Start

### 1. Install dependencies

```bash
cd civic-data-dashboard
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Run the dashboard

```bash
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501)

### 3. (Optional) Start the FastAPI server

In a separate terminal:

```bash
uvicorn api.server:app --reload --port 8000
```

The dashboard auto-detects the API and switches to **Live API** mode.

## Demo Login

| Username    | Password   |
|-------------|------------|
| admin       | civic2024  |
| researcher  | data123    |
| journalist  | press456   |

## Project Structure

```
civic-data-dashboard/
├── app.py                  # Main Streamlit application
├── api/
│   ├── server.py           # FastAPI endpoints
│   └── mock_data.py        # Mock election datasets
├── components/
│   ├── auth_ui.py          # Login page
│   ├── navbar.py           # Top navigation bar
│   ├── sidebar.py          # Sidebar navigation & settings
│   ├── metrics.py          # KPI dashboard cards
│   ├── tables.py           # AgGrid interactive tables
│   ├── charts.py           # Plotly visualizations
│   └── upload.py           # CSV/Excel import UI
├── utils/
│   ├── theme.py            # CSS & brand theming
│   ├── auth.py             # Authentication helpers
│   ├── api_client.py       # API client with fallback
│   └── import_handler.py   # Schema detection & validation
├── assets/
│   └── logo.svg            # CAP AI brand logo
├── .streamlit/
│   └── config.toml         # Streamlit theme config
└── requirements.txt
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/turnout` | Voter turnout data |
| GET | `/locations` | Polling locations |
| GET | `/results` | Election results |
| GET | `/meta/filters` | Available filter values |
| GET | `/health` | Health check |

Query parameters: `region`, `date`, `election_type`

## License

MIT
