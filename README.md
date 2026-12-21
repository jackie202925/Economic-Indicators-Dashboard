# U.S. Economic Indicators Pipeline & Dashboard

An end-to-end data pipeline and interactive dashboard for exploring U.S. economic trends using data from the Federal Reserve Economic Data (FRED) API.

## Overview

This project collects, validates, processes, and visualizes key U.S. economic indicators. It combines Python, pandas, and SQL to transform raw economic data into meaningful metrics, with a Streamlit dashboard for interactive exploration.

**Key indicators:**
- Consumer Price Index (CPI)
- Unemployment Rate
- Gross Domestic Product (GDP)
- Federal Funds Rate
- Industrial Production

## Features

- **Automated Data Collection:** Retrieves economic time-series data from the FRED API and exports it to CSV files.
- **Data Validation & Storage:** Validates incoming data and loads it into a SQLite database with indexing and duplicate protection.
- **SQL Analytics:** Uses Common Table Expressions (CTEs) and window functions to calculate:
  - Year-over-year inflation
  - GDP growth
  - Real federal funds rate
  - Inflation and unemployment correlation
- **Interactive Dashboard:** Streamlit dashboard featuring date-range filtering, headline economic metrics, historical charts, and rolling 10-year correlation analysis.
- **Secure Configuration:** Keeps API credentials outside version control using environment variables and `.gitignore`.

## Technology Stack

- Python
- pandas
- SQL (SQLite)
- FRED API (`fredapi`)
- Streamlit

## Pipeline Architecture

FRED API → Data Extraction → CSV Files → Data Validation → SQLite Database → SQL Analysis → Streamlit Dashboard

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/jackie202925/FRED-API.git
cd FRED-API
```

### 2. Set up the environment

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure your API key

Obtain an API key from [FRED](https://fred.stlouisfed.org/docs/api/api_key.html).

Create a `.env` file in the project root:

```env
FRED_API_KEY=your_api_key_here
```

### 4. Run the data pipeline

```bash
python fetch_fred_data.py
python load_to_sql.py
python analysis.py
```

### 5. Launch the dashboard

```bash
streamlit run dashboard.py
```

## Future Improvements

- Incorporate real GDP to distinguish nominal and inflation-adjusted economic growth.
- Add the 10-year Treasury yield and yield-curve recession indicators.
- Expand interactive visualizations using Plotly.
- Improve historical economic trend analysis.

## Data Source

Data provided by the [Federal Reserve Economic Data (FRED)](https://fred.stlouisfed.org/).

This project uses the FRED API and is not endorsed or certified by the Federal Reserve Bank of St. Louis.
