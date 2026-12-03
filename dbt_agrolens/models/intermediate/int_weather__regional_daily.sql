-- Clean daily regional weather observations.
-- Each source record represents a region and date.
-- Regional weather observations are approximations, not farm-level measurements.

SELECT
    NULLIF(TRIM(region), '') AS region,
    weather_date,

    temperature_mean,
    temperature_max,
    temperature_min,

    precipitation_mm,
    wind_speed_max,
    weather_code

FROM {{ ref('stg_open_meteo__rainfall') }}