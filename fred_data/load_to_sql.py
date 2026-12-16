import os
import sqlite3
import pandas as pd

CSV_PATH = os.path.join("fred_data", "all_indicators.csv")
DB_PATH = os.path.join("fred_data", "fred_data.db")

def main():
    if not os.path.exists(CSV_PATH):
        raise FileNotFoundError(
            f"Couldn't find {CSV_PATH}. Run fetch_fred_data.py first."
        )
    
    # Load the combined CSV into a DataFrame
    df = pd.read_csv(CSV_PATH, parse_dates=["date"])
    print(f"Loaded {len(df)} rows from {CSV_PATH}")

    # Connect to (or create) the SQLite database file
    conn = sqlite3.connect(DB_PATH)

    # Write the DataFrame into a table called "indicators"
    # if_exists="replace" means: if you run this script again, 
    # it wipes and reloads the table instead of duplicating rows.
    df.to_sql("indicators", conn, if_exists="replace", index=False)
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

    conn.close()


if __name__ == "__main__":
    main()