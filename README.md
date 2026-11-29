# Hourly Electricity Demand Forecasting: TVA Region

Forecasts hourly electricity demand for the TVA using public grid data and regional weather and compares the results against the TVA's own day-ahead forecasts.

Status: In progress. Data pipeline, exploratory analysis and modeling complete. Dashboard complete.

[Open the interactive dashboard](https://tva-demand-forecast.streamlit.app)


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

## Key findings 
- A LightGBM model forecasts demand one day ahead with 3.2% error (MAPE), vs. 2.3% for TVA's own day-ahead forecast and 12.2% for a simple baseline.
- Calibrated 90% prediction intervals cover 89.6% of test hours.
- Demand grew in 2025–2026 beyond historical levels. Predicting the ratio to recent demand, instead of the level, reduced the resulting bias and improved accuracy.
- Data-quality checks found six full days of missing demand, 13 impossible values, and recurring reporting problems around midnight Central time and daylight saving time changes.
- Demand follows a U-shape against temperature, lowest around 60–65°F. Extreme cold produces the highest-demand days.

## How to run
1. Install packages: `pip install -r requirements.txt`
2. Get a free API key from [EIA Open Data](https://www.eia.gov/opendata/) and create a `.env` file containing `EIA_API_KEY=your_key`
3. Run the pipeline:
   ```
   python src/fetch_eia.py
   python src/fetch_weather.py
   python src/load_database.py
   ```

## Possible improvements
- Use weather forecasts instead of observed weather for a fully realistic comparison
- Add demand data available on the morning before the forecast day, to narrow the winter gap
- Season-specific interval calibration (winter coverage is 80.5%)
- Update the dashboard automatically with fresh daily data