# Economic Indicators Pipeline

A Python and SQL pipeline that pulls key U.S. economic indicators from the
FRED API, stores them in a SQLite database, and computes inflation, growth,
and interest-rate metrics. [Dashboard coming soon.]

## What it does

1. **Fetch:** downloads five series from FRED (CPI, unemployment rate, GDP,
   federal funds rate, industrial production) and saves them as CSVs.
2. **Load:** validates the data (required columns, numeric values, no
   duplicates) and loads it into SQLite with an index on indicator and date.
3. **Analyze:** uses SQL window functions and CTEs to calculate:
   - CPI year-over-year inflation
   - GDP quarter-over-quarter growth
   - The real federal funds rate (fed funds rate minus inflation)
   - The correlation between inflation and unemployment

```
FRED API --> fetch_fred_data.py --> CSV files --> load_to_sql.py --> SQLite --> analysis.py --> result tables
```

## Tech stack

Python, pandas, SQL (SQLite), fredapi, python-dotenv

## Setup

1. Clone the repo and enter the folder:
   ```
   git clone https://github.com/jackie202925/FRED-API.git
   cd FRED-API
   ```
2. Create a virtual environment and install dependencies:
   ```
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
3. Get a free API key from [FRED](https://fred.stlouisfed.org) and create a
   `.env` file containing:
   ```
   FRED_API_KEY=your_key_here
   ```
4. Run the pipeline in order:
   ```
   python3 fetch_fred_data.py
   python3 load_to_sql.py
   python3 analysis.py
   ```

## Example output

Latest results from `analysis.py` (data through November 2026):

**Inflation and interest rates**

| Month | CPI | Inflation (YoY %) | Fed funds rate (%) | Real fed funds rate (%) |
|---|---|---|---|---|
| Jul 2026 | 332.813 | 3.54 | 3.63 | 0.09 |
| Aug 2026 | 334.131 | 3.71 | 3.63 | -0.08 |
| Sep 2026 | 336.298 | 4.02 | 3.75 | -0.27 |
| Oct 2026 | 337.476 | 4.08 | 3.88 | -0.20 |
| Nov 2026 | 337.196 | 3.73 | 3.88 | 0.15 |

**GDP growth (nominal)**

| Quarter | GDP ($B) | QoQ growth (%) |
|---|---|---|
| Q3 2025 | 31,180.5 | 1.80 |
| Q4 2025 | 31,462.5 | 0.90 |
| Q1 2026 | 31,906.3 | 1.41 |
| Q2 2026 | 32,563.0 | 2.06 |
| Q3 2026 | 33,056.2 | 1.51 |

**Inflation vs. unemployment:** correlation of 0.05 across 946 months,
essentially no linear relationship over the full history. Correlation
measures how two series move together; it does not show that one causes
the other.

## Design decisions and limitations

- **Missing values** from FRED are dropped during fetch and noted in the load step.
- **The GDP series is nominal**, so its growth includes inflation. [Real GDP
  (GDPC1) is on the roadmap.]
- **The real rate uses trailing 12-month inflation**, not expected inflation.
- **Correlation does not imply causation**, and the inflation/unemployment
  relationship changes across eras.

## Roadmap

- [ ] Streamlit dashboard with date range filtering
- [ ] Add real GDP and the 10-year Treasury yield curve spread
- [ ] Rolling correlations by decade
- [ ] [Simple forecasting model]

## Project structure

```
fetch_fred_data.py   pulls data from FRED into CSVs
load_to_sql.py       validates and loads data into SQLite
analysis.py          computes metrics and saves result tables
requirements.txt     Python dependencies
```

## Data source

This product uses the FRED® API but is not endorsed or certified by the
Federal Reserve Bank of St. Louis.
