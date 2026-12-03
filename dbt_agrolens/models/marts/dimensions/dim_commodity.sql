-- MODEL: dim_commodity
-- PURPOSE: Store distinct commodity labels from each source.
-- GRAIN: One row per source and commodity label.
-- MATERIALIZATION: Table.

WITH all_commodities AS (

    -- Current market commodities from SRID.
    SELECT
        'SRID' AS source_name,
        commodity AS source_commodity

    FROM {{ ref('int_srid__prices_cleaned') }}

    UNION

    -- Historical market commodities from WFP.
    SELECT
        'WFP' AS source_name,
        commodity AS source_commodity

    FROM {{ ref('int_wfp__prices_cleaned') }}

    UNION

    -- Agricultural commodities from FAOSTAT.
    SELECT
        'FAOSTAT' AS source_name,
        commodity AS source_commodity

    FROM {{ ref('int_faostat__production_cleaned') }}

)

SELECT
    -- Generate a repeatable key from the source and its label.
    -- Including the source prevents identical labels from
    -- different datasets from being treated as the same record.
    MD5(source_name || '|' || source_commodity) AS commodity_key,

    source_name,
    source_commodity

FROM all_commodities