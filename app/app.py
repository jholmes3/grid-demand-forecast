from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

DATA_PATH = Path(__file__).parent / "predictions.csv"
COLORS = {
    "Actual demand": "#eb6834",
    "Model forecast": "#2a78d6",
    "TVA forecast": "#1baf7a",
}

st.set_page_config(page_title="TVA Demand Forecast", layout="wide")


@st.cache_data
def load_data():
    return pd.read_csv(DATA_PATH, parse_dates=["time_local"])


def mape(actual, predicted):
    return ((actual - predicted).abs() / actual).mean() * 100


df = load_data()

# ---------- Header ----------
st.title("Forecasting Hourly Electricity Demand: TVA Region")
st.markdown(
    "A LightGBM model forecasts hourly electricity demand for the Tennessee Valley Authority "
    "one day ahead, using calendar, weather and past-demand features. This dashboard compares it "
    "with actual demand and TVA's own day-ahead forecast over 2025–2026, a period the model "
    "never saw during training."
)

# ---------- Date range picker ----------
min_date = df["time_local"].min().date()
max_date = df["time_local"].max().date()
peak_day = df.loc[df["demand"].idxmax(), "time_local"].date()
default_start = max(min_date, peak_day - pd.Timedelta(days=3))
default_end = min(max_date, peak_day + pd.Timedelta(days=3))

dates = st.date_input(
    "Date range (defaults to the week of peak demand)",
    value=(default_start, default_end),
    min_value=min_date,
    max_value=max_date,
)
if len(dates) != 2:
    st.stop()
start, end = dates

view = df[(df["time_local"].dt.date >= start) & (df["time_local"].dt.date <= end)]

# ---------- Scores ----------
inside = (view["demand"] >= view["lower_90"]) & (view["demand"] <= view["upper_90"])

col1, col2, col3 = st.columns(3)
col1.metric("Model error (MAPE)", f"{mape(view['demand'], view['model_forecast']):.2f}%")
col2.metric("TVA forecast error (MAPE)", f"{mape(view['demand'], view['tva_forecast']):.2f}%")
col3.metric("Hours inside model's 90% interval", f"{inside.mean() * 100:.0f}%")

# ---------- Chart ----------
long = view.melt(
    id_vars="time_local",
    value_vars=["demand", "model_forecast", "tva_forecast"],
    var_name="series",
    value_name="mwh",
)
long["series"] = long["series"].map({
    "demand": "Actual demand",
    "model_forecast": "Model forecast",
    "tva_forecast": "TVA forecast",
})

band = alt.Chart(view).mark_area(opacity=0.2, color=COLORS["Model forecast"]).encode(
    x=alt.X("time_local:T", title=None),
    y=alt.Y("lower_90:Q", title="Demand (MWh)", scale=alt.Scale(zero=False)),
    y2="upper_90:Q",
)

lines = alt.Chart(long).mark_line(strokeWidth=2).encode(
    x="time_local:T",
    y="mwh:Q",
    color=alt.Color(
        "series:N",
        scale=alt.Scale(domain=list(COLORS), range=list(COLORS.values())),
        legend=alt.Legend(title=None, orient="top"),
    ),
    tooltip=[
        alt.Tooltip("time_local:T", title="Time", format="%b %d, %I %p"),
        alt.Tooltip("series:N", title="Series"),
        alt.Tooltip("mwh:Q", title="MWh", format=",.0f"),
    ],
)

st.altair_chart((band + lines).interactive(bind_y=False))
st.caption("Shaded band: the model's calibrated 90% prediction interval. Hover over a line to see exact values.")

# ---------- Notes ----------
st.markdown(
    "**Overall test-period results:** model 3.2% MAPE, TVA 2.3%, simple baseline (same hour last week) 12.2%.  \n"
    "**Limitation:** the model uses actual observed weather, while TVA relied on weather forecasts, "
    "so the comparison slightly favors the model."
)