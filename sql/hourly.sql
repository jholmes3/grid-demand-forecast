DROP TABLE IF EXISTS hourly;

CREATE TABLE hourly AS
WITH
demand AS (
    SELECT period,
           MAX(CASE WHEN type = 'D' THEN value END) AS demand,
           MAX(CASE WHEN type = 'DF' THEN value END) AS tva_forecast
    FROM eia_raw
    GROUP BY period
),
weather AS (
    SELECT SUBSTR(time, 1, 13) AS period,
           AVG(temperature_2m) AS avg_temp,
           AVG(relative_humidity_2m) AS avg_humidity
    FROM weather_raw
    GROUP BY period
)
SELECT demand.period,
       demand.demand,
       demand.tva_forecast,
       weather.avg_temp,
       weather.avg_humidity
FROM demand
JOIN weather ON demand.period = weather.period;