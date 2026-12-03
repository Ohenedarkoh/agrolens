
-- ============================================================
-- MODEL: fct_prices_historical
-- PURPOSE: Store historical food price observations from WFP.
-- SOURCE: int_wfp__prices_cleaned
-- GRAIN: One row per retained WFP price observation.
-- MATERIALIZATION: Table.
-- ============================================================

SELECT

    -- Convert the observation date into the YYYYMMDD format
    -- used by the shared date dimension.
    CAST(TO_CHAR(w.price_date, 'YYYYMMDD') AS INTEGER) AS date_key,

    -- Retrieve the matching dimension keys.
    -- These keys connect the fact table to its dimensions.
    c.commodity_key,
    r.region_key,
    m.market_key,

    -- Preserve the original observation date.
    w.price_date,

    -- Identify the dataset that supplied this observation.
    -- source_name is not present in the WFP intermediate model,
    -- so we assign its known source explicitly.
    'WFP' AS source_name,

    -- Preserve geographical information from the WFP dataset.
    w.region,
    w.district,
    w.market,

    -- Preserve the original commodity label.
    w.commodity,

    -- Retain both original and USD price values.
    -- Do not assume or perform any currency conversion here.
    w.price,
    w.usd_price,

    -- Preserve the original currency and measurement unit.
    w.currency,
    w.unit,

    -- Retain price classification and source quality information.
    w.price_type,
    w.price_flag,

    -- Preserve WFP's original market identifier and coordinates.
    w.market_id,
    w.latitude,
    w.longitude

FROM {{ ref('int_wfp__prices_cleaned') }} AS w

-- Match each WFP commodity to its source-specific dimension record.
LEFT JOIN {{ ref('dim_commodity') }} AS c
    ON w.commodity = c.source_commodity
    AND c.source_name = 'WFP'

-- Match each WFP region to its source-specific dimension record.
LEFT JOIN {{ ref('dim_region') }} AS r
    ON w.region = r.source_region
    AND r.source_name = 'WFP'

-- Match the market using its WFP market ID and name.
-- The source condition prevents accidental matches with SRID.
LEFT JOIN {{ ref('dim_market') }} AS m
    ON w.market_id = m.market_id
    AND w.market = m.market
    AND m.source_name = 'WFP'
