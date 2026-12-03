-- Pull raw market price records from the SRID source table
WITH source AS (

    SELECT *
    FROM {{ source('srid', 'srid_market_prices') }}

),

-- Select, rename, and cast fields to target data types
renamed AS (

    SELECT
        region, -- Administrative region where the market is located
        district, -- District within the region
        CAST(date AS DATE) AS price_date, -- Cast date string/timestamp to DATE as price_date
        market, -- Name of the market
        source AS source_name, -- Rename source to source_name to avoid CTE name collision
        _geolocation AS geolocation, -- Geographic coordinates for the market
        commodity, -- Agricultural commodity being priced
        CAST(price AS DECIMAL(18, 4)) AS price, -- Cast price to fixed-point decimal with 4 decimal places
        market_day, -- Indicator or day of the market session
        CAST(year AS SMALLINT) AS year, -- Cast year to SMALLINT
        CAST(month AS SMALLINT) AS month, -- Cast month to SMALLINT
        CAST(week AS SMALLINT) AS week, -- Cast week number to SMALLINT
        type AS price_type -- Rename type to price_type for clarity

    FROM source

)

-- Output the staged market price records
SELECT *
FROM renamed