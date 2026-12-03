-- Pull raw historical price records from the WFP source table
WITH source AS (

    SELECT *
    FROM {{ source('wfp', 'wfp_historical_prices') }}

),

-- Select, rename, and cast fields to target data types
renamed AS (

    SELECT
        CAST(date AS DATE) AS price_date, -- Cast date to DATE as price_date
        admin1 AS region, -- Map first-level administrative division to region
        admin2 AS district, -- Map second-level administrative division to district
        market, -- Name of the market
        market_id, -- Unique identifier for the market
        CAST(latitude AS DECIMAL(10, 6)) AS latitude, -- Cast latitude to high-precision decimal
        CAST(longitude AS DECIMAL(10, 6)) AS longitude, -- Cast longitude to high-precision decimal
        category, -- High-level commodity category
        commodity, -- Agricultural commodity or food item being priced
        commodity_id, -- Unique identifier for the commodity
        unit, -- Measurement unit for the reported price
        priceflag AS price_flag, -- WFP price collection or data flag
        pricetype AS price_type, -- Type of price observation (e.g., retail, wholesale)
        currency, -- Local currency code for the reported price
        CAST(price AS DECIMAL(18, 4)) AS price, -- Cast local price to fixed-point decimal with 4 decimal places
        CAST(usdprice AS DECIMAL(18, 4)) AS usd_price -- Cast USD-equivalent price to fixed-point decimal with 4 decimal places

    FROM source

)

-- Output the staged WFP historical price records
SELECT *
FROM renamed