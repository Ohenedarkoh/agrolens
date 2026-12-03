-- Clean FAOSTAT agricultural production observations.
-- Preserve production measures, units, and source-quality flags.
-- Do not filter out estimated, imputed, or externally sourced values.

SELECT
    NULLIF(TRIM(domain_code), '') AS domain_code,
    NULLIF(TRIM(domain), '') AS domain,

    NULLIF(TRIM(area_code_m49), '') AS area_code_m49,
    NULLIF(TRIM(country_or_area), '') AS country_or_area,

    NULLIF(TRIM(element_code), '') AS element_code,
    NULLIF(TRIM(element), '') AS element,

    NULLIF(TRIM(item_code_cpc), '') AS item_code_cpc,
    NULLIF(TRIM(commodity), '') AS commodity,

    CAST(year AS INTEGER) AS year,

    NULLIF(TRIM(unit), '') AS unit,
    CAST(NULLIF(TRIM(production_value), '') AS DECIMAL(18, 4))
        AS production_value,

    NULLIF(TRIM(flag), '') AS flag,
    NULLIF(TRIM(flag_description), '') AS flag_description,
    NULLIF(TRIM(note), '') AS note

FROM {{ ref('stg_faostat__production') }}