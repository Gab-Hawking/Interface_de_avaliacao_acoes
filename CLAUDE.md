# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Running the Application

```bash
streamlit run app.py
```

Or use the Windows batch script: `exe_app.bat`

## Installing Dependencies

```bash
pip install -r requirements.txt
pip install streamlit pandas numpy
```

Note: `requirements.txt` only lists `yfinance>=1.2.0`; streamlit, pandas, and numpy must be installed separately.

## Architecture Overview

This is a Streamlit-based fundamental stock analysis tool supporting US and Brazilian equities. The data flow is:

1. **Input** — user provides tickers (e.g. `AAPL`, `PETR4.SA`) and selects an investor profile
2. **Fetching** (`data/fetcher.py` + `data/cache_manager.py`) — pulls raw data from Yahoo Finance via `yfinance`, with Streamlit `@st.cache_data` TTLs: 1h prices, 12h company info, 24h financial statements
3. **Analysis** — two parallel passes:
   - `analysis/fundamentals.py` — computes 25+ quantitative metrics (valuation, profitability, efficiency, debt, liquidity, growth, quality)
   - `analysis/qualitative.py` — computes governance proxy, competitive moat, and sector-based risk factors
4. **Scoring** (`analysis/scoring.py`) — normalizes metrics against benchmarks (`config/scoring_weights.py`) and applies profile-specific weights to produce a 0–100 score with letter grade
5. **Rendering** (`ui/pages/`) — Streamlit pages display the scored results with Plotly charts and CSS-styled metric cards

## Investor Profiles

Three profiles in `config/scoring_weights.py` each carry different category weights across 8 dimensions (valuation, profitability, efficiency, debt, liquidity, growth, quality, qualitative):

- **Conservador** — emphasizes debt (20%) and quality (20%)
- **Moderado** — balanced weights
- **Agressivo** — emphasizes growth (25%)

## Key Data Models (`data/schemas.py`)

- `RawStockData` — raw yfinance output
- `StockAnalysis` — complete fundamental + qualitative metrics
- `ScoredStock` — final output holding `ProfileScore` for all three profiles

## Configuration (`config/`)

- `settings.py` — cache TTLs, alert thresholds (e.g. Debt/EBITDA > 4.0 triggers alert), sector risk mappings, and yfinance row-label mappings for parsing financial statements
- `scoring_weights.py` — benchmark ranges for metric normalization and per-profile category weights

## UI Structure (`ui/`)

- `pages/home.py` — ticker input and profile selection
- `pages/single_analysis.py` — detailed view for one stock
- `pages/comparison.py` — side-by-side view for up to 10 stocks
- `pages/methodology.py` — static explanation page
- `styles.py` — all custom CSS (dark theme, gradient headers, metric cards)
- `charts.py` — all chart rendering logic

## Navigation

`app.py` manages Streamlit session state and page routing. `_run_analysis()` orchestrates the full fetch → analyze → score pipeline before handing results to the page renderers.
