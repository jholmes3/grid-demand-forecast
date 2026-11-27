# Hourly Electricity Demand Forecasting: TVA Region

Forecasts hourly electricity demand for the TVA using public grid data and regional weather and compares the results against the TVA's own day-ahead forecasts.

Status: In progress. Data pipeline, exploratory analysis and modeling complete. Dashboard in now in progress.

## Data
- **Electricity demand and TVA's day-ahead forecast**, hourly, 2019–2026, from the U.S. Energy Information Administration Open Data API
- **Weather** (temperature and humidity), hourly, for Nashville, Knoxville, Memphis, Chattanooga and Huntsville, from Open-Meteo

## Project structure
```
src/fetch_eia.py         Download demand and forecast data from the EIA API
src/fetch_weather.py     Download hourly weather for five cities
src/load_database.py     Load raw data into SQLite and build the hourly table
sql/hourly.sql           SQL that pivots, averages and joins demand and weather
notebooks/01_explore.ipynb   Data-quality checks and exploratory analysis
```

## Key findings so far
- Demand follows a U-shape against temperature, lowest around 60–65°F. Extreme cold produces the highest-demand days.
- Demand peaks around 6 p.m. Central and is lowest on Sundays and in April and October.
- Data-quality checks found six full days of missing demand, 12 impossible values, and reporting problems around midnight Central time and daylight saving time changes.

## How to run
1. Install packages: `pip install -r requirements.txt`
2. Get a free API key from [EIA Open Data](https://www.eia.gov/opendata/) and create a `.env` file containing `EIA_API_KEY=your_key`
3. Run the pipeline:
   ```
   python src/fetch_eia.py
   python src/fetch_weather.py
   python src/load_database.py
   ```

## Next steps
- Build features and train baseline and gradient-boosted models
- Compare model accuracy against TVA's day-ahead forecast
- Build an interactive dashboard