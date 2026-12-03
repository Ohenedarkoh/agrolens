# Phase 6 – dbt Transformations

## 1. Overview

Phase 6 implemented the transformation layer of AgroLens using dbt Core and Amazon Redshift.

The objective was to transform the four raw datasets into clean, structured, analytics-ready models that can support agricultural market analysis and downstream reporting.

The transformation architecture consists of three layers:

1. **Staging:** Standardizes and exposes raw source data.
2. **Intermediate:** Applies source-specific cleaning and preparation.
3. **Marts:** Organizes the transformed data into analytical dimensions and fact tables.

## 2. Technology Stack

- dbt Core 1.11.7
- dbt-redshift 1.11.2
- Amazon Redshift Serverless
- Python 3.13.7
- SQL
- Git

## 3. Transformation Architecture

### Staging Layer

Location: `models/staging/`

The staging layer provides standardized views of the four raw datasets.

| Model | Source |
|---|---|
| `stg_srid__market_prices` | SRID market prices |
| `stg_wfp__historical_prices` | WFP historical prices |
| `stg_faostat__production` | FAOSTAT production |
| `stg_open_meteo__rainfall` | Open-Meteo weather |

The source definitions are maintained in `models/staging/sources.yml`.

All four staging models were built successfully as views.

### Intermediate Layer

Location: `models/intermediate/`

The intermediate layer applies source-specific cleaning while preserving the meaning and characteristics of each dataset.

| Model | Responsibility |
|---|---|
| `int_srid__prices_cleaned` | Trims inconsistent text, fills missing market names and removes exact duplicate observations. |
| `int_wfp__prices_cleaned` | Standardizes text fields while preserving original prices, currencies, units and price flags. |
| `int_faostat__production_cleaned` | Standardizes text and numeric fields while preserving measurement types and quality flags. |
| `int_weather__regional_daily` | Standardizes regional daily weather observations. |

These models were materialized as views.

#### Important cleaning decisions

**SRID**
- Filled 434 missing market names with Techiman based on source profiling.
- Trimmed inconsistent whitespace.
- Removed exact duplicate observations.
- Preserved different prices for the same market, commodity, date and price type because these may represent legitimate observations.

The cleaned dataset contains 10,768 observations.

**WFP**
- Preserved both original price and USD price fields.
- Retained price types, units, currencies and price flags.
- Did not remove observations during cleaning.

The dataset contains 39,038 observations.

**FAOSTAT**
- Preserved production, yield and harvested-area measures separately.
- Retained official, estimated, externally sourced and imputed records.
- Preserved source quality flags and descriptions.

The dataset contains 1,152 observations.

**Open-Meteo**
- Preserved daily regional weather observations.
- Retained temperature, precipitation, wind speed and weather code.
- Treated regional weather measurements as approximations rather than farm-level observations.

The dataset contains 72,300 observations.

## 4. Marts Layer

Location: `models/marts/`

The marts layer contains four dimensions and four fact tables. All marts are materialized as Redshift tables.

### Dimension Tables

| Model | Grain | Purpose |
|---|---|---|
| `dim_date` | One row per calendar date | Shared calendar dimension covering 1961–2025. |
| `dim_commodity` | One row per source and commodity label | Preserves source-specific commodity identities. |
| `dim_region` | One row per source and region label | Preserves original geographical labels without assuming different source boundaries are equivalent. |
| `dim_market` | One row per source-specific market identity | Stores market details, including WFP coordinates where available. |

The dimensions use generated keys to support relationships with the fact tables.

### Fact Tables

| Model | Source | Grain |
|---|---|---|
| `fct_prices_current` | SRID | One retained current price observation |
| `fct_prices_historical` | WFP | One retained historical price observation |
| `fct_production` | FAOSTAT | One retained production measure observation |
| `fct_weather_daily` | Open-Meteo | One regional weather observation per date |

Current and historical market prices were intentionally kept in separate fact tables because their source structures and coverage differ.

The production fact preserves the measurement type and unit so production, yield and harvested area are not incorrectly combined.

The weather fact supports regional weather analysis. Any relationship between rainfall and agricultural production should be interpreted as an association, not proof of causation.

## 5. Materialization Strategy

The following materialization strategy was configured in `dbt_project.yml`:

| Layer | Materialization | Reason |
|---|---|---|
| Staging | View | Provides a lightweight standardized representation of raw data. |
| Intermediate | View | Applies cleaning without unnecessarily duplicating data. |
| Marts | Table | Stores analytics-ready dimensions and facts for downstream queries and reporting. |

## 6. Data Quality Testing

Data quality tests were defined in `models/marts/schema.yml`.

A total of **37 dbt data tests** were executed successfully.

The tests covered:

- Not-null checks on dimension and fact keys.
- Uniqueness checks on dimension primary keys.
- Relationship checks between fact-table foreign keys and their corresponding dimensions.

### Test Results

| Result | Count |
|---|---:|
| Passed | 37 |
| Warned | 0 |
| Failed | 0 |
| Skipped | 0 |

Command executed:

```bash
dbt test
```

Result: `PASS=37 WARN=0 ERROR=0 SKIP=0`

## 7. Final Fact Table Validation

The final fact-table row counts were checked directly in Amazon Redshift.

| Fact table | Final row count |
|---|---:|
| `fct_prices_current` | 10,768 |
| `fct_prices_historical` | 39,038 |
| `fct_production` | 1,152 |
| `fct_weather_daily` | 72,300 |

The final counts matched the expected cleaned intermediate datasets, confirming that the dimension joins did not multiply or remove observations.

## 8. Known Limitations and Design Considerations

1. **Commodity labels:** Source-specific commodity names are preserved. No unverified cross-source commodity mappings were introduced.
2. **Regional boundaries:** Regional labels are source-aware. Different geographical definitions are not assumed to be equivalent.
3. **Market coordinates:** WFP provides market coordinates, while SRID does not provide usable coordinates in the inspected records. Missing SRID coordinates were not fabricated.
4. **Weather coverage:** Open-Meteo measurements represent regional locations and should not be interpreted as direct farm-level weather measurements.
5. **Market surrogate keys:** `dim_market` currently uses `ROW_NUMBER()` to generate sequential keys. These keys can change if new markets are added and the dimension is rebuilt. A stable key strategy should be implemented before persistent incremental fact loading.
6. **Price interpretation:** Different price observations were preserved rather than averaged or arbitrarily selected.

## 9. Phase Outcome

Phase 6 successfully established the transformation and analytical modelling layer of AgroLens.

Completed deliverables:

- Four staging models.
- Four intermediate models.
- Four dimension tables.
- Four fact tables.
- Thirty-seven passing dbt data quality tests.
- Final fact-table row-count validation.

The resulting Redshift marts provide the structured analytical foundation for the next phase: **Airflow orchestration**.