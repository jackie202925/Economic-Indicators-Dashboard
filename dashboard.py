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
        df = pd.real_sql(f"SELECT * FROM {table_name}", conn)
    df["date"] = pd.to_datetime(df["date"])
    return df.set_index("date")

@st.cache_data
def load_unemployment():
    """Unemployment comes from the raw indicators table."""
    with closing(sqlite3.connect(DB_PATH)) as conn:
        df = pd.real_sql(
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

start_date, end_date = st.siderbar.slider(
    "Date range",
    min_value=min_date,
    max_value=max_date,
    value=(default_start, max_date),
)
start, end = pd.Timestamp(start_date), pd.Timestamp(end_date)

inflation_view = inflation.loc[start:end]
gdp_view = gdp_growth.loc[start:end]
real_view = real_rate.loc[start:end]