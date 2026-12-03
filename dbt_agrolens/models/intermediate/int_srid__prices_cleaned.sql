
-- Clean current SRID market price observations.
-- The source profiling identified:
-- 1. Inconsistent whitespace in text fields.
-- 2. 434 missing market names, all associated with Techiman.
-- 3. Exact duplicate rows.
-- 4. Multiple legitimate prices for the same market/date/commodity/type.
--
-- We remove exact duplicates only. Different prices are retained.

WITH cleaned AS (

    SELECT
        TRIM(region) AS region,
        TRIM(district) AS district,
        price_date,

        -- Profiling confirmed missing market names occur in Techiman.
        COALESCE(NULLIF(TRIM(market), ''), 'Techiman') AS market,

        TRIM(source_name) AS source_name,
        NULLIF(TRIM(geolocation), '') AS geolocation,
        TRIM(commodity) AS commodity,
        price,
        market_day,
        year,
        month,
        week,
        LOWER(TRIM(price_type)) AS price_type

    FROM {{ ref('stg_srid__market_prices') }}

)

-- DISTINCT removes rows identical across all selected columns.
-- It does not collapse observations with different prices.
SELECT DISTINCT
    region,
    district,
    price_date,
    market,
    source_name,
    geolocation,
    commodity,
    price,
    market_day,
    year,
    month,
    week,
    price_type

FROM cleaned
