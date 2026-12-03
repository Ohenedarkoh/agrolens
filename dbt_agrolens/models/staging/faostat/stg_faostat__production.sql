-- Pull raw production records from the FAOSTAT source table
WITH source AS (

    SELECT *
    FROM {{ source('faostat', 'fao_production') }}

),

-- Standardize column names and cast fields to target data types
renamed AS (

    SELECT
        domain_code, -- Code identifying the FAOSTAT domain
        domain, -- Name of the FAOSTAT domain
        area_code_m49, -- UN M49 numeric code for the geographic area
        area AS country_or_area, -- Standardized name for country or area
        element_code, -- Code identifying the measured element
        element, -- Description of the measured element
        item_code_cpc, -- Central Product Classification code for the item
        item AS commodity, -- Standardized name for the agricultural commodity
        TRY_CAST(year AS INTEGER) AS year, -- Cast year to integer, returning NULL if invalid
        unit, -- Measurement unit for the reported value
        TRY_CAST(value AS DECIMAL(20, 4)) AS production_value, -- Cast value to fixed-point decimal, returning NULL if invalid
        flag, -- FAOSTAT data quality or collection flag code
        flag_description, -- Human-readable explanation of the flag
        note -- Additional source notes on the record

    FROM source

)

-- Output the cleaned staging records
SELECT *
FROM renamed