-- Clean historical WFP food price observations.
-- Preserve all observations, including different price types,
-- currencies, and price flags.

SELECT
    price_date,

    NULLIF(TRIM(region), '') AS region,
    NULLIF(TRIM(district), '') AS district,
    NULLIF(TRIM(market), '') AS market,

    market_id,
    latitude,
    longitude,

    NULLIF(TRIM(category), '') AS category,
    NULLIF(TRIM(commodity), '') AS commodity,
    commodity_id,

    NULLIF(TRIM(unit), '') AS unit,
    NULLIF(TRIM(price_flag), '') AS price_flag,
    LOWER(NULLIF(TRIM(price_type), '')) AS price_type,
    UPPER(NULLIF(TRIM(currency), '')) AS currency,

    price,
    usd_price

FROM {{ ref('stg_wfp__historical_prices') }}