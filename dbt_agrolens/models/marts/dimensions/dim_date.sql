
-- MODEL: dim_date
-- PURPOSE: Create a shared calendar dimension for AgroLens.
-- GRAIN: One row per calendar date.
-- MATERIALIZATION: Table.

WITH RECURSIVE date_spine (date_day) AS (

    -- 1. Start the calendar on 1 January 1961.
    -- Explicitly declare the starting value as DATE.
    SELECT CAST('1961-01-01' AS DATE)

    UNION ALL

    -- 2. Generate the next calendar date.
    -- DATEADD adds one day to the previous date.
    -- CAST ensures the result remains DATE rather than TIMESTAMP.
    SELECT CAST(DATEADD(day, 1, date_day) AS DATE)

    FROM date_spine

    -- 3. Stop when the calendar reaches 31 December 2025.
    WHERE date_day < CAST('2025-12-31' AS DATE)

)

-- 4. Create the calendar attributes.
SELECT

    -- Integer date key in YYYYMMDD format.
    -- Example: 2025-07-16 becomes 20250716.
    CAST(TO_CHAR(date_day, 'YYYYMMDD') AS INTEGER) AS date_key,

    -- Actual calendar date.
    date_day AS full_date,

    -- Calendar year, quarter and month.
    EXTRACT(YEAR FROM date_day) AS year,
    EXTRACT(QUARTER FROM date_day) AS quarter,
    EXTRACT(MONTH FROM date_day) AS month,

    -- Readable month name.
    TO_CHAR(date_day, 'FMMonth') AS month_name,

    -- Day within the month.
    EXTRACT(DAY FROM date_day) AS day_of_month,

    -- Redshift: Sunday = 0, Saturday = 6.
    EXTRACT(DOW FROM date_day) AS day_of_week,

    -- Readable weekday name.
    TO_CHAR(date_day, 'FMDay') AS day_name,

    -- Identify Saturday and Sunday as weekends.
    CASE
        WHEN EXTRACT(DOW FROM date_day) IN (0, 6)
        THEN TRUE
        ELSE FALSE
    END AS is_weekend,

    -- First day of the corresponding month.
    DATE_TRUNC('month', date_day)::DATE AS month_start_date,

    -- First day of the corresponding quarter.
    DATE_TRUNC('quarter', date_day)::DATE AS quarter_start_date,

    -- First day of the corresponding year.
    DATE_TRUNC('year', date_day)::DATE AS year_start_date

FROM date_spine
