"""
Economic Indicators Dashboard 
-----------------------------
Pulls a handful of key economic indicators from the FRED API 
and saves them as clean CSVs, ready to be loaded into SQL later. 
"""

import os
import pandas as pd
from fredapi import Fred

FRED_API_KEY = os.environ.get("FRED_API_KEY", "1a1c5c412d6d5eb9439d9c99126fcca8")

INDICATORS = {
    "CPIAUCSL": "cpi",                  # Consumer Price Index (Inflation)
    "UNRATE": "unemployment_rate",      # Unemployment Rate
    "GDP": "gdp",                       # Gross Domestic Product
    "FEDFUNDS": "fed_funds_rate",       # Federal Funds Rate
    "INDPRO": "industrial_production",  # Industrial Production Index
}

OUTPUT_DIR = "fred_data"

COLUMNS = ["date", "series_id", "indicator", "title", "frequency", "units", "value"]

def get_api_key():
    """Read the key from the environment. Never hardcode it in this file."""
    key = os.environ.get("FRED_API_KEY")
    if not key:
        raise RuntimeError(
            "FRED_API_KEY is not set. Add it to a .env file "
            "(FRED_API_KEY=1a1c5c412d6d5eb9439d9c99126fcca8) or set it as an environment variable."
        )
    return key

def fetch_one(fred, series_id, friendly_name):
    """Download one series and return it as a tidy long-format DataFrame."""
    data = fred.get_series(series_id)
    info = fred.get_series_info(series_id)

    df = data.reset_index()
    df.columns = ["date", "value"]

    # FRED uses "." for missing observations; fredapi turns those into NaN.
    # We drop them so every row in the output has a real value.
    df = df.dropna(subset=["value"])


    # Plain YYYY-MM-DD text sorts correctly
    df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")

    df["series_id"] = series_id
    df["indicator"] = friendly_name
    df["title"] = info.get("title")
    df["frequency"] = info.get("frequency_short")
    df["units"] = info.get("units_short")

    return df[COLUMNS]

def main():
    fred = Fred(api_key=FRED_API_KEY)
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    all_series = []
    failed = []

    for series_id, friendly_name in INDICATORS.items():
        print(f"Pulling {series_id} ({friendly_name})...")
        try:
            df = fetch_one(fred, series_id, friendly_name)
        except Exception as e:
            print(f"  !! failed to fetch {series_id}: {e}")
            failed.append(series_id)
            continue

        # Save individual CSV (handy for inspection)
        out_path  = os.path.join(OUTPUT_DIR, f"{friendly_name}.csv")
        df.to_csv(out_path, index=False)
        print(f"  -> saved {len(df)} rows to {out_path}")
        all_series.append(df)

    if not all_series:
        raise RuntimeError("No series were fetched successfully.")
    
    combined = pd.concat(all_series, ignore_index=True)
    combined = combined.sort_values(["indicator", "date"])
    combined_path = os.path.join(OUTPUT_DIR, "all_indicators.csv")
    combined.to_csv(combined_path, index=False)
    print(f"\nSaved combined dataset: {combined_path} ({len(combined)} rows total)")

    if failed:
        print(f"WARNING: these series failed and are missing: {', '.join(failed)}")

if __name__ == "__main__":
    main()