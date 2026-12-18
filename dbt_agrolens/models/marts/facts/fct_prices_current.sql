
-- ============================================================
-- MODEL: fct_prices_current
-- PURPOSE: Store cleaned current market price observations.
-- SOURCE: SRID
-- GRAIN: One row per retained SRID price observation.
-- ============================================================

SELECT
    -- Date dimension key.
    CAST(TO_CHAR(s.price_date, 'YYYYMMDD') AS INTEGER) AS date_key,

    -- Dimension keys.
    c.commodity_key,
    r.region_key,
    m.market_key,

    -- Source information.
    s.source_name,
    s.price_date,
    s.region,
    s.district,
    CASE
        WHEN UPPER(TRIM(s.market)) = 'NANA BOSOMAH'
            THEN 'Nana Bosomah'
        WHEN UPPER(TRIM(s.market)) = 'WA MARKET'
            THEN 'Wa Market'
        ELSE TRIM(s.market)
    END AS market,
    s.commodity,

    -- Price observation details.
    s.price,
    s.price_type,
    s.market_day,

    -- Additional source attributes.
    s.source_name AS price_source,
    s.year,
    s.month,
    s.week

FROM {{ ref('int_srid__prices_cleaned') }} AS s

LEFT JOIN {{ ref('dim_commodity') }} AS c
    ON s.commodity = c.source_commodity
    AND c.source_name = 'SRID'

LEFT JOIN {{ ref('dim_region') }} AS r
    ON s.region = r.source_region
    AND r.source_name = 'SRID'

LEFT JOIN {{ ref('dim_market') }} AS m
    ON s.market = m.market
    AND s.region = m.source_region
    AND s.district = m.district
    AND m.source_name = 'SRID'
