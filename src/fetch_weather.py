from pathlib import Path

import pandas as pd
import requests

PROJECT_ROOT = Path(__file__).resolve().parent.parent
URL = "https://archive-api.open-meteo.com/v1/archive"

CITIES = {
    "Nashville": (36.16, -86.78),
    "Knoxville": (35.96, -83.92),
    "Memphis": (35.15, -90.05),
    "Chattanooga": (35.05, -85.31),
    "Huntsville": (34.73, -86.59)
}


def fetch_city_weather(name, lat, lon, start, end):
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": start,
        "end_date": end,
        "hourly": "temperature_2m,relative_humidity_2m",
        "temperature_unit": "fahrenheit",
        "timezone": "UTC"
    }
    response = requests.get(URL, params=params, timeout=120)
    response.raise_for_status()

    hourly = response.json()["hourly"]
    df = pd.DataFrame(hourly)
    df["city"] = name
    return df


if __name__ == "__main__":
    all_cities = []
    for name, (lat, lon) in CITIES.items():
        print(f"Fetching {name}...")
        df = fetch_city_weather(name, lat, lon, "2019-01-01", "2026-11-22")
        all_cities.append(df)

    weather = pd.concat(all_cities, ignore_index=True)
    out_dir = PROJECT_ROOT / "data" / "raw"
    out_dir.mkdir(parents=True, exist_ok=True)
    weather.to_csv(out_dir / "weather.csv", index=False)
    print(f"Saved {len(weather)} rows")