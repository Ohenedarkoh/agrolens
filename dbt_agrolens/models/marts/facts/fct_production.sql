
-- MODEL: fct_production
-- PURPOSE: Store Ghana's agricultural production observations.
-- SOURCE: FAOSTAT
-- GRAIN: One row per retained FAOSTAT observation.
-- MATERIALIZATION: Table.

SELECT

    -- FAOSTAT provides annual observations.
    -- Use 1 January of the observation year as its date key.
    CAST(
        TO_CHAR(TO_DATE(CAST(f.year AS VARCHAR) || '-01-01', 'YYYY-MM-DD'), 'YYYYMMDD')
        AS INTEGER
    ) AS date_key,

    -- Match the commodity to its FAOSTAT dimension record.
    c.commodity_key,

    -- Preserve the original geographical area.
    r.region_key,

    -- Retain the source and original observation details.
    'FAOSTAT' AS source_name,
    f.country_or_area,
    f.year,
    f.commodity,

    -- Keep the measurement type and unit.
    -- Production, yield and harvested area are different measures.
    f.element,
    f.unit,
    f.production_value,

    -- Preserve FAOSTAT's data-quality flags.
    f.flag,
    f.flag_description,
    f.note

FROM {{ ref('int_faostat__production_cleaned') }} AS f

-- Match the FAOSTAT commodity.
LEFT JOIN {{ ref('dim_commodity') }} AS c
    ON f.commodity = c.source_commodity
    AND c.source_name = 'FAOSTAT'

-- Match FAOSTAT's country or area label.
LEFT JOIN {{ ref('dim_region') }} AS r
    ON f.country_or_area = r.source_region
    AND r.source_name = 'FAOSTAT'
