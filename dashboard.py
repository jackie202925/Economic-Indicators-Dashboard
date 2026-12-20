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
