
-- MODEL: dim_market
-- PURPOSE: Store market information from SRID and WFP.
-- GRAIN: One row per source-specific market identity.

WITH all_markets AS (

    -- Current markets from SRID.
    SELECT DISTINCT
        'SRID' AS source_name,
        region AS source_region,
        district,
        market,
        CAST(NULL AS INTEGER) AS market_id,
        CAST(NULL AS DECIMAL(18, 4)) AS latitude,
        CAST(NULL AS DECIMAL(18, 4)) AS longitude

    FROM {{ ref('int_srid__prices_cleaned') }}

    WHERE market IS NOT NULL

    UNION ALL

    -- Historical markets from WFP.
    SELECT DISTINCT
        'WFP' AS source_name,
        region AS source_region,
        district,
        market,
        CAST(market_id AS INTEGER) AS market_id,
        latitude,
        longitude

    FROM {{ ref('int_wfp__prices_cleaned') }}

    WHERE market IS NOT NULL

)

SELECT
    -- Assign a sequential identifier to each market.
    ROW_NUMBER() OVER (
        ORDER BY source_name, market, source_region, district
    ) AS market_key,

    source_name,
    source_region,
    district,
    market,
    market_id,
    latitude,
    longitude

FROM all_markets
