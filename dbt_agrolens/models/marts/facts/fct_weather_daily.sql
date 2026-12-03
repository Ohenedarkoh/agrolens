
-- ============================================================
-- MODEL: fct_weather_daily
-- PURPOSE: Store daily weather observations across Ghanaian regions.
-- SOURCE: Open-Meteo
-- GRAIN: One row per region per date.
-- MATERIALIZATION: Table.
-- ============================================================

SELECT

    -- Convert the weather date into the shared date dimension key.
    CAST(TO_CHAR(w.weather_date, 'YYYYMMDD') AS INTEGER) AS date_key,

    -- Match the weather region to its dimension record.
    r.region_key,

    -- Identify the source.
    'OPEN_METEO' AS source_name,

    -- Preserve the original observation location and date.
    w.region,
    w.weather_date,

    -- Daily temperature measurements in degrees Celsius.
    w.temperature_mean,
    w.temperature_max,
    w.temperature_min,

    -- Daily precipitation in millimetres.
    w.precipitation_mm,

    -- Maximum wind speed.
    w.wind_speed_max,

    -- Original weather classification code.
    w.weather_code

FROM {{ ref('int_weather__regional_daily') }} AS w

-- Match each weather observation to its source-specific region.
LEFT JOIN {{ ref('dim_region') }} AS r
    ON w.region = r.source_region
    AND r.source_name = 'OPEN_METEO'
