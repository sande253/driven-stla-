# DRIVEN - Regional Automotive Dispatch Intelligence

DRIVEN is a Flask + HTML decision intelligence dashboard for Stellantis India (Jeep and Citroen) that answers:

> Before we dispatch units to dealers, where should they go, which variant, how many, and why?

The app ships with a deterministic national simulation covering 120 modeled markets, 360 staged dispatch resources, and a three-layer model:

1. Regional Demand Map
2. Competitive Gap Scanner
3. Dispatch Recommendation Engine (RIVET card output)

## Pages

- `/` - War-room dashboard with India map centerpiece, interactive primary markets, competitor weakness overlay toggle, and dispatch card
- `/analytics` - Market insights with KPI cards, charts, top opportunities, regional recommendation table, and resource allocation queue
- `/api/regions` - JSON payload with regional recommendation details, plus `limit`, `action`, `scope`, and `q` filters
- `/api/resources` - JSON payload of staged dispatch resources with `limit`, `status`, and `q` filters
- `/healthz` - lightweight health endpoint for uptime checks and monitoring

## Tech

- Python + Flask (server-rendered pages)
- Bootstrap 5
- Chart.js
- `uv` for dependency management

## Quick start (uv)

```bash
uv sync
uv run python smoke_test.py
uv run python main.py
```

Open http://127.0.0.1:5010/

## Environment knobs

Use these environment variables to run the app more like a deployed service:

- `DRIVEN_ENV=production`
- `DRIVEN_HOST=0.0.0.0`
- `DRIVEN_PORT=5010`
- `DRIVEN_API_DEFAULT_LIMIT=50`
- `DRIVEN_API_MAX_LIMIT=250`

## Notes

- Data is simulated, deterministic, and repeatable for demo, pitch, and QA use.
- Dispatch outcomes are classified as `Dispatch` (green), `Hold` (amber), and `Redirect` (red).
- EMI window is used instead of sticker price for recommendation clarity.

