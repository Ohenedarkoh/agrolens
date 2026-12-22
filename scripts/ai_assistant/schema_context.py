
SCHEMA_CONTEXT = """
AGROLENS ANALYTICS WAREHOUSE

The warehouse uses a star schema.
Fact tables contain measurements and observations.
Dimension tables provide descriptive information.

FACT TABLES

1. analytics.fct_prices_current

Purpose:
Contains current agricultural market price observations from SRID.

Grain:
One row per retained SRID price observation.

Important columns:
- price_date: Date of the price observation.
- commodity: Commodity name.
- region: Region where the market is located.
- district: District where the market is located.
- market: Market name.
- price: Recorded price.
- price_type: Type of price observation.
- market_day: Market day.
- price_source: Source of the price record.
- date_key: Foreign key to dim_date.
- commodity_key: Foreign key to dim_commodity.
- region_key: Foreign key to dim_region.
- market_key: Foreign key to dim_market.

2. analytics.fct_prices_historical

Purpose:
Contains historical agricultural market price observations from WFP.

Grain:
One row per retained WFP price observation.

Important columns:
- price_date: Date of the price observation.
- commodity: Commodity name.
- region: Region associated with the market.
- district: District associated with the market.
- market: Market name.
- price: Recorded price.
- usd_price: Price converted to USD.
- currency: Original currency.
- unit: Measurement unit for the price.
- price_type: Type of price observation.
- price_flag: Source quality or observation flag.
- market_id: WFP market identifier.
- latitude: Market latitude.
- longitude: Market longitude.
- date_key: Foreign key to dim_date.
- commodity_key: Foreign key to dim_commodity.
- region_key: Foreign key to dim_region.
- market_key: Foreign key to dim_market.

3. analytics.fct_production

Purpose:
Contains agricultural production statistics from FAOSTAT.

Grain:
One row per retained FAOSTAT production observation.

Important columns:
- year: Observation year.
- country_or_area: Country or area reported by FAOSTAT.
- commodity: Commodity name.
- element: Measurement category, such as production, yield or harvested area.
- unit: Measurement unit.
- production_value: Recorded measurement value.
- flag: FAOSTAT observation flag.
- flag_description: Explanation of the flag.
- note: Additional source information.
- date_key: Foreign key to dim_date.
- commodity_key: Foreign key to dim_commodity.
- region_key: Foreign key to dim_region.

Important:
Filter element and unit before aggregating production_value.
Do not combine production, yield and harvested area as though they were the same measurement.

4. analytics.fct_weather_daily

Purpose:
Contains daily regional weather observations from Open-Meteo.

Grain:
One row per region per date.

Important columns:
- weather_date: Weather observation date.
- region: Region associated with the weather observation.
- temperature_mean: Mean daily temperature.
- temperature_max: Maximum daily temperature.
- temperature_min: Minimum daily temperature.
- precipitation_mm: Daily precipitation in millimetres.
- wind_speed_max: Maximum daily wind speed.
- weather_code: Weather condition code.
- date_key: Foreign key to dim_date.
- region_key: Foreign key to dim_region.

Important:
Weather observations are regional and daily, not market-level.
Do not describe regional rainfall as rainfall measured at an individual market.


DIMENSION TABLES

5. analytics.dim_date

Purpose:
Provides calendar information for analysing observations by date.

Grain:
One row per calendar date.

Important columns:
- date_key: Date identifier in YYYYMMDD format.
- full_date: Full calendar date.
- year: Calendar year.
- quarter: Calendar quarter.
- month: Month number.
- month_name: Month name.
- day_of_month: Day number.
- day_of_week: Day of week, Sunday = 0 and Saturday = 6.
- day_name: Day name.
- is_weekend: Indicates whether the date is a weekend.
- month_start_date: First date of the month.
- quarter_start_date: First date of the quarter.
- year_start_date: First date of the year.

6. analytics.dim_commodity

Purpose:
Provides source-specific commodity labels.

Grain:
One row per source and commodity label.

Important columns:
- commodity_key: Unique commodity dimension key.
- source_name: Source of the commodity record.
- source_commodity: Original commodity label.

Important:
Commodity labels can differ between sources.
Use commodity_key when joining a fact table to this dimension.

7. analytics.dim_region

Purpose:
Provides source-specific region labels.

Grain:
One row per source and region label.

Important columns:
- region_key: Unique region dimension key.
- source_name: Source of the region record.
- source_region: Original region or area label.

Important:
FAOSTAT country_or_area values are not necessarily Ghanaian administrative regions.
Do not assume every region label represents a Ghanaian region.

8. analytics.dim_market

Purpose:
Provides market information from SRID and WFP.

Grain:
One row per source and market identity.

Important columns:
- market_key: Unique market dimension key.
- source_name: Source of the market record.
- source_region: Original region label.
- district: District name.
- market: Market name.
- market_id: Source market identifier, where available.
- latitude: Market latitude, where available.
- longitude: Market longitude, where available.

Important:
Market identities are source-specific.
SRID and WFP market records should not automatically be treated as the same market.





JOIN RELATIONSHIPS

Use these relationships when joining fact tables to dimensions:

fct_prices_current:
- date_key = dim_date.date_key
- commodity_key = dim_commodity.commodity_key
- region_key = dim_region.region_key
- market_key = dim_market.market_key

fct_prices_historical:
- date_key = dim_date.date_key
- commodity_key = dim_commodity.commodity_key
- region_key = dim_region.region_key
- market_key = dim_market.market_key

fct_production:
- date_key = dim_date.date_key
- commodity_key = dim_commodity.commodity_key
- region_key = dim_region.region_key

fct_weather_daily:
- date_key = dim_date.date_key
- region_key = dim_region.region_key

ANALYTICAL RULES

1. Always use the dimension keys when joining fact tables to dimensions.

2. Do not join fact tables directly using commodity or region names when a dimension key is available.

3. Do not blindly combine fct_prices_current and fct_prices_historical.
   They come from different sources and have different structures,
   periods and measurement conventions.

4. When analysing FAOSTAT production, filter element and unit
   appropriately before aggregating production_value.

5. Weather data is regional and daily.
   Do not assume it represents weather measured at an individual market.

6. When comparing rainfall and agricultural prices, describe
   the relationship as an association, not proof of causation.

7. Use dim_date for calendar-based analysis where appropriate.

8. Always qualify table names with the analytics schema.

9. Use clear column aliases for calculated results.

10. Do not invent tables or columns that are not documented here.


COMMODITY NAMING RULES

For SRID current prices (analytics.fct_prices_current):

1. Commodity labels in the warehouse may differ from common names.

2. Maize:
   - "Maize Yellow"
   - "white maize"

   When a user asks for maize generally, include both labels.
   When a user specifies yellow maize, use "Maize Yellow".
   When a user specifies white maize, use "white maize".

3. Rice:
   - "Rice Imported non perfumed"
   - "Rice Imported perfumed"
   - "Rice Local non perfumed"
   - "Rice Local perfumed"

   When a user asks for rice generally, include all four labels.
   Preserve individual rice categories when the user asks for a breakdown.

4. Do not assume that a common commodity name exactly matches
   the commodity label stored in the warehouse.

5. Use case-insensitive matching where appropriate.

6. When grouping multiple commodity varieties together,
   clearly identify the grouping in the result.

"""
