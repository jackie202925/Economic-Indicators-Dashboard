"""
Economic Indicators Dashboard - Step 4: Dashboard
-------------------------------------------------
Interactive Streamlit app that reads the tables created by analysis.py.
"""

import os 
import sqlite3
from contextlib import closing

import pandas as pd
import streamlit as st

DB_PATH = os.path.join("fred_data", "fred_data.db")

st.set_page_config(page_title="Economic Indicators Dashboard", layout="wide")

@st.cache_data
def load_table(table_name):
    """Read one of the result tables, with the date column as the index."""
    with closing(sqlite3.connect(DB_PATH)) as conn:
        df = pd.read_sql(f"SELECT * FROM {table_name}", conn)
    df["date"] = pd.to_datetime(df["date"])
    return df.set_index("date")

@st.cache_data
def load_unemployment():
    """Unemployment comes from the raw indicators table."""
    with closing(sqlite3.connect(DB_PATH)) as conn:
        df = pd.read_sql(
            "SELECT date, value AS unemployment_rate "
            "FROM indicators WHERE indicator = 'unemployment_rate'", conn,
        )
    df["date"] = pd.to_datetime(df["date"])
    return df.set_index("date")

def show_metric(column, label, series, unit="%"):
    """Show the latest value, with the change from the previous period."""
    latest = series.iloc[-1]
    change = latest - series.iloc[-2]
    column.metric(label, f"{latest:.2f}{unit}", f"{change:+.2f} pp")

# Load Data
if not os.path.exists(DB_PATH):
    st.error(
        f"Couldn't find {DB_PATH}. Run fetch_fred_data.py, load_to_sql.py "
        "and analysis.py first."
    )
    st.stop()

inflation = load_table("cpi_inflation")
gdp_growth = load_table("gdp_growth")
real_rate = load_table("real_fed_funds_rate")
unemployment = load_unemployment()

# Sidebar: date range
st.sidebar.header("Filters")
min_date = inflation.index.min().date()
max_date = inflation.index.max().date()
default_start = max(min_date, (inflation.index.max() - pd.DateOffset(years=20)).date())

start_date, end_date = st.sidebar.slider(
    "Date range",
    min_value=min_date,
    max_value=max_date,
    value=(default_start, max_date),
)
start, end = pd.Timestamp(start_date), pd.Timestamp(end_date)

inflation_view = inflation.loc[start:end]
gdp_view = gdp_growth.loc[start:end]
real_view = real_rate.loc[start:end]

st.sidebar.caption(
    "Data: FRED, Federal Reserve Bank of St. Louis. "
    "This product uses the FRED API but is not endorsed or certified by the "
    "Federal Reserve Bank of St. Louis."
)

# Header and Latest Values
st.title("U.S. Economic Indicators Dashboard")
st.caption(
    f"Latest data: {inflation.index.max():%B %Y}. "
    "Use the sidebar to change the date range."
)

col1, col2, col3, col4 = st.columns(4)
show_metric(col1, "Inflation (YoY)", inflation["inflation_yoy_pct"])
show_metric(col2, "Fed funds rate", real_rate["fed_funds_rate"])
show_metric(col3, "Real fed funds rate", real_rate["real_fed_funds_rate"])
show_metric(col4, "GDP growth (QoQ, nominal)", gdp_growth["gdp_growth_qoq_pct"])

# Charts
left, right = st.columns(2)

with left:
    st.subheader("Inflation (year over year, %)")
    st.line_chart(inflation_view["inflation_yoy_pct"])

with right:
    st.subheader("GDP growth (quarter over quarter, %)")
    st.bar_chart(gdp_view["gdp_growth_qoq_pct"])

st.subheader("Federal funds rate vs. inflation (%)")
st.line_chart(
    real_view[["fed_funds_rate", "inflation_yoy_pct", "real_fed_funds_rate"]]
)
st.caption(
    "The real rate is the fed funds rate minus trailing 12-month inflation. "
    "When it is negative, borrowing costs are below inflation"
)

# Rolling correlation
st.subheader("Inflation vs. unemployment: rolling 10-year correlation")
joined = inflation[["inflation_yoy_pct"]].join(unemployment, how="inner")
rolling = (
    joined["inflation_yoy_pct"].rolling(120).corr(joined["unemployment_rate"]).dropna()
)
if rolling.empty:
    st.info("Not enough history yet to compute a 10-year rolling correlation.")
else:
    st.line_chart(rolling.loc[start:end].rename("rolling_correlation"))
    st.caption(
        "Each point is the correlation over the previous 120 months. "
        "The sign changes across eras, which is why the full-history "
        "correlation is close to zero. "
    )

# Raw Data
with st.expander("Show data tables"):
    st.write("Inflation")
    st.dataframe(inflation_view)
    st.write("GDP growth")
    st.dataframe(gdp_view)
    st.write("Real federal funds rate")
    st.dataframe(real_view)