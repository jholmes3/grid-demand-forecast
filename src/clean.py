import sqlite3
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "data" / "grid.db"


def load_clean_data():
    """Load the hourly table, remove impossible values, and add time columns."""
    conn = sqlite3.connect(DB_PATH)
    try:
        df = pd.read_sql("SELECT * FROM hourly", conn)
    finally:
        conn.close()

    # Impossible values found in notebooks/01_explore.ipynb (Section 4)
    bad_demand = (df["demand"] < 5000) | (df["demand"] > 40000)
    df.loc[bad_demand, "demand"] = float("nan")
    df.loc[df["tva_forecast"] < 5000, "tva_forecast"] = float("nan")

    # EIA times are UTC; convert to Central (Section 7a)
    df["time_utc"] = pd.to_datetime(df["period"], format="%Y-%m-%dT%H", utc=True)
    df["time_local"] = df["time_utc"].dt.tz_convert("America/Chicago")

    return df