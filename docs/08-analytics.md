# Phase 8 --- Analytics and BI Dashboards

**Project:** AgroLens\
**Status:** Complete\
**BI tool:** Metabase\
**Warehouse:** Amazon Redshift Serverless\
**Analytics schema:** `analytics`

## 1. Objective

Phase 8 delivered the analytics and business-intelligence layer for
AgroLens. The transformed warehouse models were connected to Metabase
and used to build three dashboards covering current Ghanaian market
prices, historical price behaviour, and weather and agricultural
production patterns.

The dashboards are intended to make the warehouse outputs easier to
explore and communicate. They are analytical views of the available
datasets, not forecasts or proof of causal relationships.

## 2. Metabase and warehouse connection

A separate local Metabase instance was configured for AgroLens and
connected to the Redshift database:

-   Metabase URL: `http://localhost:3001`
-   Database: `agrolens`
-   Schema exposed to Metabase: `analytics`
-   Read-only database user: `metabase_reader`
-   Connection: Redshift Serverless using the configured warehouse
    endpoint and port `5439`

The Metabase instance was run directly on Windows using the Metabase JAR
and its embedded H2 application database. It is a local development
setup, not a production deployment. Keep the H2 application database
backed up. Do not commit database passwords, session secrets, or other
credentials.

The read-only Metabase user was granted usage on the `analytics` schema
and SELECT access to its tables, with default privileges configured for
future tables created by the warehouse owner.

## 3. Dashboards delivered

### 3.1 Ghana Agricultural Market Overview

**Purpose:** Provide a snapshot of the latest available SRID
market-price observations.

Saved questions and dashboard content:

-   `KPI - Total Markets`
-   `KPI - Commodities Tracked`
-   `KPI - Average Price`
-   `KPI - Latest Data Date`
-   `Average Price by Commodity`
-   `Average Price by Region`
-   `Top 10 Most Expensive Markets`
-   `Price Range by Commodity`
-   `Market Prices Detail`

Key metric definitions:

-   **Total Markets:** Count of distinct non-null market names in
    `fct_prices_current`.
-   **Commodities Tracked:** Count of distinct non-null commodity names
    in `fct_prices_current`.
-   **Average Price:** Mean of non-null prices in `fct_prices_current`.
-   **Latest Data Date:** Maximum `price_date` in `fct_prices_current`.
-   **Average Price by Commodity / Region:** Mean price grouped by
    commodity or region.
-   **Top 10 Most Expensive Markets:** Top ten market--commodity
    combinations by average price. This is not a ranking of markets
    independently of commodity.
-   **Price Range by Commodity:** Minimum, median, and maximum recorded
    price by commodity.
-   **Market Prices Detail:** Observation-level table showing date,
    region, district, market, commodity, price, and price type.

The price-range visual uses a bar chart with stacking disabled so the
minimum, median, and maximum measures can be viewed side by side rather
than as a stacked total.

### 3.2 Historical Price Analysis

**Purpose:** Explore historical WFP price observations and identify
longer-term price patterns.

Saved questions and dashboard content:

-   `KPI - Historical Markets`
-   `KPI - Historical Commodities`
-   `KPI - Historical Date Range`
-   `Historical Price Trends by Commodity`
-   `Average Historical Price by Commodity`
-   `Monthly Price Seasonality`
-   `Historical Price by Market`

Key metric definitions:

-   **Historical Markets:** Count of distinct non-null market names in
    `fct_prices_historical`.
-   **Historical Commodities:** Count of distinct non-null commodity
    names in `fct_prices_historical`.
-   **Historical Date Range:** Minimum and maximum `price_date` in the
    historical fact table.
-   **Historical Price Trends by Commodity:** Monthly average price by
    commodity over time.
-   **Average Historical Price by Commodity:** Average price grouped by
    commodity, currency, and unit.
-   **Monthly Price Seasonality:** Average price by calendar month and
    commodity across the available historical years.
-   **Historical Price by Market:** Top fifteen market--commodity
    combinations by average recorded price, retaining region, currency,
    and unit in the grouping.

Prices should only be compared when their currency and measurement unit
are compatible. The historical dataset includes currency and unit
fields, so comparisons across unlike units or currencies can be
misleading.

### 3.3 Weather and Production Insights

**Purpose:** Explore regional rainfall patterns and Ghana's recorded
agricultural production trends.

Saved questions and dashboard content:

-   `KPI - Total Regions Tracked`
-   `KPI - Total Production Records`
-   `KPI - Historical Weather Coverage`
-   `Annual Rainfall Trends by Region`
-   `Average Annual Rainfall by Region`
-   `Rainfall and Commodity Price Relationship`
-   `Agricultural Production Trends`

Key metric definitions:

-   **Total Regions Tracked:** Count of distinct region names in
    `fct_weather_daily`.
-   **Total Production Records:** Row count of `fct_production`.
-   **Historical Weather Coverage:** Minimum and maximum `weather_date`
    in `fct_weather_daily`.
-   **Annual Rainfall Trends by Region:** Sum of daily precipitation by
    year and region, displayed as annual rainfall in millimetres.
-   **Average Annual Rainfall by Region:** Average of each region's
    annual rainfall totals across the available weather years.
-   **Rainfall and Commodity Price Relationship:** Exploratory
    comparison of annual regional rainfall totals with annual average
    historical commodity prices after normalizing region text for the
    join.
-   **Agricultural Production Trends:** Annual production values grouped
    by commodity and unit, using FAOSTAT records where
    `element = 'Production'`.

The rainfall--price comparison is exploratory. It does not establish
that rainfall causes price changes. Regional rainfall is an
approximation of weather conditions across markets in a region, and
regional naming or coverage differences can affect which observations
match.

Production values must be interpreted within their measurement units. Do
not compare absolute production values across commodities when their
units differ.

## 4. Data sources and coverage

The analytics layer draws on the following sources:

  -----------------------------------------------------------------------
  Source                  Role in AgroLens        Available coverage
  ----------------------- ----------------------- -----------------------
  SRID market prices      Current market-price    April--October 2025
                          snapshot                

  WFP historical prices   Historical market-price 2006--2023
                          baseline                

  Open-Meteo weather      Daily regional weather  15 January 2006--31
                          observations            October 2025

  FAOSTAT production      Annual crop production  1961--2024
                          context                 
  -----------------------------------------------------------------------

Weather observations cover ten Ghanaian regions represented in the
prepared dataset. The SRID current snapshot and WFP historical baseline
have different coverage and should not be treated as one continuous,
fully interchangeable price series.

## 5. Analytical limitations and interpretation

1.  **Different source periods:** SRID is a recent snapshot, while WFP
    provides the historical price baseline. Their observations have
    different time coverage and source characteristics.
2.  **Currency and units:** Historical prices contain currency and unit
    fields. Avoid direct comparisons unless these dimensions are
    compatible.
3.  **Market naming:** Market names may contain spelling,
    capitalization, or whitespace variations. Canonical naming should be
    maintained in dbt models where appropriate.
4.  **Regional matching:** Regional labels can differ between datasets.
    A text-normalized join helps with formatting differences but cannot
    guarantee that all regional names represent equivalent geographic
    coverage.
5.  **Rainfall interpretation:** Rainfall is an approximate regional
    measure. Observed relationships with prices are associations, not
    evidence of causation.
6.  **Production units:** FAOSTAT production values may use different
    units across commodities. Compare each commodity's trend within its
    own unit.
7.  **Local BI deployment:** The current Metabase setup is intended for
    local development and portfolio demonstration, not production
    hosting.

## 6. Screenshot evidence

Add dashboard screenshots to the repository under:

``` text
docs/
└── screenshots/
    ├── dashboard-01-market-overview.png
    ├── dashboard-02-historical-price-analysis.png
    └── dashboard-03-weather-production-insights.png
```

Recommended capture checklist:

-   Open each dashboard in Metabase.
-   Adjust the browser zoom so the dashboard title and its main visuals
    are visible.
-   Capture the full dashboard, using more than one screenshot if the
    dashboard extends beyond one screen.
-   Avoid including database credentials, personal account details, or
    other sensitive information.
-   Save the screenshots using the filenames above.

Once the screenshots are available, embed them in this document with
relative Markdown links, for example:

``` markdown
![Ghana Agricultural Market Overview](screenshots/dashboard-01-market-overview.png)
```

## 7. Phase 8 completion summary

Phase 8 established a working BI layer over the AgroLens Redshift
analytics schema and delivered three Metabase dashboards:

-   Current Ghanaian market-price overview.
-   Historical WFP price analysis.
-   Regional rainfall and agricultural production insights.

The dashboards expose summary KPIs, commodity and regional comparisons,
historical trends, detailed observations, and exploratory weather/price
analysis. Data-source differences and analytical limitations are
documented so that dashboard users can interpret the results
responsibly.

**Next phase:** Phase 9 --- CI/CD and Monitoring.
