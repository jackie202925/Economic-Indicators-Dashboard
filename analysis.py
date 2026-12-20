"""
Economic Indicators Dashboard - Step 3: Analysis
------------------------------------------------
Reads the raw 'indicators' table and computes:
  1. CPI year-over-year inflation
  2. GDP quarter-over-quarter growth
  3. The real federal funds rate (fed funds rate minus inflation)
  4. The correlation between unemployment and inflation

Results are saved back into the database as new tables so the dashboard
can read them directly. Safe to re-run.
"""

import os
import sqlite3
from contextlib import closing 

import pandas as pd

DB_PATH = os.path.join("fred_data", "fred_data.db")

#. Inflation: how much did prices rise vs. the same month a year ago?
INFLATION_SQL = """
SELECT
    date, 
    value AS cpi,
    ROUND((value / LAG(value, 12) OVER (ORDER BY date) - 1) * 100, 2)
        AS inflation_yoy_pct
FROM indicators
WHERE indicator = 'cpi'
ORDER BY date
"""
# 2. GDP Growth
GDP_GROWTH_SQL = """
SELECT
    date, 
    value AS gdp,
    ROUND((value / LAG(value, 1) OVER (ORDER BY date) - 1) * 100, 2)
        AS gdp_growth_qoq_pct
FROM indicators 
WHERE indicator = 'gdp'
ORDER BY date
"""

# 3. Real Interest Rate
REAL_RATE_SQL = """
WITH inflation AS (
    SELECT
        date,
        (value / LAG(value, 12) OVER (ORDER BY date) - 1) * 100 AS inflation_yoy_pct
    FROM indicators
    WHERE indicator = 'cpi'
)
SELECT
    f.date,
    f.value AS fed_funds_rate,
    ROUND(i.inflation_yoy_pct, 2) AS inflation_yoy_pct,
    ROUND(f.value - i.inflation_yoy_pct, 2) AS real_fed_funds_rate
FROM indicators AS f
JOIN inflation AS i ON f.date = i.date
WHERE f.indicator = 'fed_funds_rate'
  AND i.inflation_yoy_pct IS NOT NULL
  ORDER BY f.date
"""

# 4. Unemployment alongside inflation
UNEMPLOYMENT_SQL = """
SELECT date, value AS unemployment_rate 
FROM indicators
WHERE indicator = 'unemployment_rate'
ORDER BY date
"""

def show_latest(title, df, rows=5):
    """Print the most recent rows of a result"""
    print(f"\n{title} (latest {rows} rows)")
    print(df.tail(rows).to_string(index=False))

def main():
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(
            f"Couldn't find {DB_PATH}. Run fetch_fred_data.py and the load script first."
        )
    
    with closing(sqlite3.connect(DB_PATH)) as conn:
        inflation = pd.read_sql(INFLATION_SQL, conn)
        gdp_growth = pd.read_sql(GDP_GROWTH_SQL, conn)
        real_rate = pd.read_sql(REAL_RATE_SQL, conn)
        unemployment = pd.read_sql(UNEMPLOYMENT_SQL, conn)

        # The first 12 months of CPI (and first GDP quarter) have nothing to
        # compare against, so their growth values are empty. Drop them.
        inflation = inflation.dropna(subset=["inflation_yoy_pct"])
        gdp_growth = gdp_growth.dropna(subset=["gdp_growth_qoq_pct"])

        # Save the results as tables for the dashboard to use
        inflation.to_sql("cpi_inflation", conn, if_exists="repalce", index=False)
        gdp_growth.to_sql("gdp_growth", conn, if_exists="repalce", index=False)
        real_rate.to_sql("real_fed_funds_rate", conn, if_exists="repalce", index=False)
        conn.commit()

    show_latest("CPI year-over-year inflation (%)", inflation)
    show_latest("GDP growth, quarter over quarter (%)", gdp_growth)
    show_latest("Real federal funds rate (%)", real_rate)

    combined = inflation.merge(unemployment, on="date", how="inner")
    corr = combined["inflation_yoy_pct"].corr(combined["unemployment_rate"])
    print(
        f"\nCorrelation between inflation and unemployment "
        f"({len(combined)} months): {corr:.2f}"
    )
    print("(Correlation measures how two series move together; it does not")
    print(" show that one causes the other.)")

if __name__ == "__main__":
    main()