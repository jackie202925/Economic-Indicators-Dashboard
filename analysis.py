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

