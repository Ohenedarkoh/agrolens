-- ============================================================
-- MODEL: dim_region
-- PURPOSE: Store distinct regional labels from each source.
-- GRAIN: One row per source and region label.
-- MATERIALIZATION: Table.
-- ============================================================

WITH all_regions AS (

    -- Current market price regions from SRID.
    SELECT
        'SRID' AS source_name,
        region AS source_region

    FROM {{ ref('int_srid__prices_cleaned') }}

    UNION

    -- Historical market price regions from WFP.
    SELECT
        'WFP' AS source_name,
        region AS source_region

    FROM {{ ref('int_wfp__prices_cleaned') }}

    UNION

    -- FAOSTAT country or area names.
    -- These are not necessarily equivalent to Ghanaian regions.
    SELECT
        'FAOSTAT' AS source_name,
        country_or_area AS source_region

    FROM {{ ref('int_faostat__production_cleaned') }}

    UNION

    -- Regional weather observations from Open-Meteo.
    SELECT
        'OPEN_METEO' AS source_name,
        region AS source_region

    FROM {{ ref('int_weather__regional_daily') }}

)

SELECT
    -- Source-aware deterministic key.
    MD5(source_name || '|' || source_region) AS region_key,

    source_name,
    source_region

FROM all_regions
WHERE source_region IS NOT NULL