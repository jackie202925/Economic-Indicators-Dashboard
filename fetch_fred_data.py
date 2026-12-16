"""
Economic Indicators Dashboard 
-----------------------------
Pulls a handful of key economic indicators from the FRED API 
and saves them as clean CSVs, ready to be loaded into SQL later. 
"""

import os
import pandas as pd
from fredapi import Fred

FRED_API_KEY = os.environ.get("FRED_API_KEY", "70e8298b7f14e099ab5337ec80404578")

INDICATORS = {
    "CPIAUCSL": "cpi",                  # Consumer Price Index (Inflation)
    "UNRATE": "unemployment_rate",      # Unemployment Rate
    "GDP": "gdp",                       # Gross Domestic Product
    "FEDFUNDS": "fed_funds_rate",       # Federal Funds Rate
    "INDPRO": "industrial_production",  # Industrial Production Index
}

OUTPUT_DIR = "fred_data"

def main():
    fred = Fred(api_key=FRED_API_KEY)
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    all_series = []

    for series_id, friendly_name in INDICATORS.items():
        print(f"Pulling {series_id} ({friendly_name})...")
        data = fred.get_series(series_id)

        # Turn into a tidy long-format DataFrame: date, indicator, value
        df = data.reset_index()
        df.columns = ["date", "value"]
        df["indicator"] = friendly_name
        df["series_id"] = series_id

        # Reorder columns
        df = df[["date", "series_id", "indicator", "value"]]

        # Save individual CSV (handy for inspection)
        out_path  = os.path.join(OUTPUT_DIR, f"{friendly_name}.csv")
        df.to_csv(out_path, index=False)
        print(f"  -> saved {len(df)} rows to {out_path}")

        all_series.append(df)

    combined = pd.concat(all_series, ignore_index=True)
    combined = combined.sort_values(["indicator", "date"])
    combined_path = os.path.join(OUTPUT_DIR, "all_indicators.csv")
    combined.to_csv(combined_path, index=False)
    print(f"\nSaved combined dataset: {combined_path} ({len(combined)} rows total)")


if __name__ == "__main__":
    main()