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

[Paste a short chunk of your analysis.py output here, in a code block, and
say what it shows, e.g. "Inflation and the real fed funds rate as of
November 2026."]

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
