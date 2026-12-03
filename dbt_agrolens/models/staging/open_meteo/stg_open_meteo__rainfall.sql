-- Pull raw weather and rainfall records from the Open-Meteo source table
WITH source AS (

    SELECT *
    FROM {{ source('open_meteo', 'open_meteo_rainfall') }}

),

-- Select, rename, and cast fields to target data types
renamed AS (

    SELECT
        region, -- Geographic region associated with the observation
        CAST(date AS DATE) AS weather_date, -- Cast observation date to DATE as weather_date
        CAST(temperature_2m_mean AS DECIMAL(8, 2)) -- Cast 2-meter mean temperature to fixed-point decimal
            AS temperature_mean, -- Standardized name for mean temperature
        CAST(temperature_2m_max AS DECIMAL(8, 2)) -- Cast 2-meter maximum temperature to fixed-point decimal
            AS temperature_max, -- Standardized name for maximum temperature
        CAST(temperature_2m_min AS DECIMAL(8, 2)) -- Cast 2-meter minimum temperature to fixed-point decimal
            AS temperature_min, -- Standardized name for minimum temperature
        CAST(precipitation_sum AS DECIMAL(10, 2)) -- Cast total precipitation to fixed-point decimal
            AS precipitation_mm, -- Standardized name indicating precipitation in millimeters
        CAST(wind_speed_10m_max AS DECIMAL(8, 2)) -- Cast 10-meter maximum wind speed to fixed-point decimal
            AS wind_speed_max, -- Standardized name for maximum wind speed
        CAST(weather_code AS SMALLINT) AS weather_code -- Cast WMO weather condition code to SMALLINT

    FROM source

)

-- Output the staged Open-Meteo rainfall and weather records
SELECT *
FROM renamed