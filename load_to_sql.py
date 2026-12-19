import os
import sqlite3
from contextlib import closing

import pandas as pd

CSV_PATH = os.path.join("fred_data", "all_indicators.csv")
DB_PATH = os.path.join("fred_data", "fred_data.db")

REQUIRED_COLUMNS = {"date", "series_id", "indicator", "value"}

def load_and_validate(csv_path):
    """Read the CSV and check it before it goes anywhere near the database"""
    if not os.path.exists(csv_path):
        raise FileNotFoundError(
            f"Couldn't find {csv_path}. Run fetch_fred_data.py first."
        )

    df = pd.read_csv(csv_path)
    print(f"Loaded {len(df)} rows from {csv_path}")

    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"CSV is missing required columns: {sorted(missing)}")

    #Validate dates, then store them as plain YYYY-MM-DD text
    df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")

    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    null_count = df["value"].isna().sum()
    if null_count:
        print(f"Dropping {null_count} rows with missing values")
        df = df.dropna(subset=["value"])
    
    dupes = df.duplicated(subset=["indicator", "date"]).sum()
    if dupes:
        raise ValueError(f"Found {dupes} duplicate indicator/date rows in the CSV")
    
    return df

def main():
    df = load_and_validate(CSV_PATH)

    with closing(sqlite3.connect(DB_PATH)) as conn:
        df.to_sql("indicators", conn, if_exists="replace", index=False)
        
        conn.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_indicator_date "
            "ON indicators (indicator, date)"
        )
        conn.commit()
        print(f"Loaded data into table 'indicators' in {DB_PATH}")

    # Quick santity check: run a real SQL query against what we just loaded
        check = pd.read_sql(
            """
            SELECT indicator, COUNT(*) AS num_rows,
                MIN(date) AS earliest, MAX(date) AS latest
            FROM indicators
            GROUP BY indicator
            ORDER BY indicator
            """,
            conn, 
        )
        print("\nSanity check - rows per indicator:")
        print(check.to_string(index=False))

if __name__ == "__main__":
    main()