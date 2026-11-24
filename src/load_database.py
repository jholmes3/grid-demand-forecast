import sqlite3
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
DB_PATH = PROJECT_ROOT / "data" / "grid.db"


if __name__ == "__main__":
    eia = pd.read_csv(RAW_DIR / "tva_demand.csv")
    weather = pd.read_csv(RAW_DIR / "weather.csv")

    conn = sqlite3.connect(DB_PATH)
    try:
        eia.to_sql("eia_raw", conn, if_exists="replace", index=False)
        weather.to_sql("weather_raw", conn, if_exists="replace", index=False)

        sql = (PROJECT_ROOT / "sql" / "hourly.sql").read_text()
        conn.executescript(sql)

        count = conn.execute("SELECT COUNT(*) FROM hourly").fetchone()[0]
        print(f"Built hourly table with {count} rows")
    finally:
        conn.close()

    print(f"Loaded {len(eia)} EIA rows and {len(weather)} weather rows into {DB_PATH.name}")