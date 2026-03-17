# DRIVEN - Regional Automotive Dispatch Intelligence

DRIVEN is a Flask + HTML decision intelligence dashboard for Stellantis India (Jeep and Citroen) that answers:

> Before we dispatch units to dealers, where should they go, which variant, how many, and why?

The app ships with realistic simulated data for 12 Indian regions and a three-layer model:

1. Regional Demand Map
2. Competitive Gap Scanner
3. Dispatch Recommendation Engine (RIVET card output)

## Pages

- `/` - War-room dashboard with India map centerpiece, interactive city nodes, competitive weakness overlay toggle, and RIVET recommendation card
- `/analytics` - Market insights and analytics with KPI cards, action split, demand direction profile, buyer class chart, top opportunities, and regional/gap tables
- `/api/regions` - JSON payload with regional recommendation details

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

Open http://127.0.0.1:5000/

## Notes

- Data is simulated for demo and pitch use.
- Dispatch outcomes are classified as `Dispatch` (green), `Hold` (amber), and `Redirect` (red).
- EMI window is used instead of sticker price for recommendation clarity.

