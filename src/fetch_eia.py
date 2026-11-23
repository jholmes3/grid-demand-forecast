import os
import time

import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("EIA_API_KEY")
URL = "https://api.eia.gov/v2/electricity/rto/region-data/data/"


def fetch_eia(start, end, respondent="TVA"):
    """Download hourly demand (D) and day-ahead forecast (DF) data."""
    rows = []
    offset = 0
    page_size = 5000

    while True:
        params = {
            "api_key": API_KEY,
            "frequency": "hourly",
            "data[0]": "value",
            "facets[respondent][]": respondent,
            "facets[type][]": ["D", "DF"],
            "start": start,
            "end": end,
            "sort[0][column]": "period",
            "sort[0][direction]": "asc",
            "offset": offset,
            "length": page_size,
        }
        response = requests.get(URL, params=params, timeout=60)
        response.raise_for_status()

        batch = response.json()["response"]["data"]
        rows.extend(batch)
        print(f"Got {len(batch)} rows (total so far: {len(rows)})")

        if len(batch) < page_size:
            break
        offset += page_size
        time.sleep(0.5)

    return pd.DataFrame(rows)


if __name__ == "__main__":
    df = fetch_eia(start="2019-01-01T00", end="2026-11-22T23")
    os.makedirs("data/raw", exist_ok=True)
    df.to_csv("data/raw/tva_demand.csv", index=False)
    print(f"Saved {len(df)} rows to data/raw/tva_demand.csv")