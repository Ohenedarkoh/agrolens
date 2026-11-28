# Phase 5: Data Ingestion

## 1. Overview

This phase implements the raw data ingestion layer for AgroLens. Its purpose is to collect the project's source datasets and land them in the Amazon S3 data lake for subsequent processing and transformation.

The ingestion process uses Python, `boto3`, and the Open-Meteo Historical Weather API.

Four data sources are ingested:

- Ghana Statistical Research and Information Directorate (SRID) market prices.
- World Food Programme (WFP) historical food prices.
- FAOSTAT agricultural production data.
- Open-Meteo historical weather data.

The ingestion layer focuses on extracting and storing source data. Data cleaning, standardisation, transformation, and analytical modelling are handled in later project phases.

## 2. Ingestion Architecture

The ingestion process follows this sequence:

1. Locate and perform basic checks on the three locally stored CSV source files.
2. Upload the original CSV files to the appropriate S3 prefixes.
3. Request historical weather observations from Open-Meteo for ten Ghanaian regions.
4. Save each weather API response locally as a JSON file.
5. Upload each JSON file to the rainfall prefix in S3.

The Python application separates source-specific ingestion functions from the shared S3 upload function.

### Project modules

| Module | Responsibility |
|---|---|
| `src/agrolens/ingestion/srid.py` | Locates and checks the SRID CSV file. |
| `src/agrolens/ingestion/wfp.py` | Locates and checks the WFP CSV file. |
| `src/agrolens/ingestion/faostat.py` | Locates and checks the FAOSTAT CSV file. |
| `src/agrolens/ingestion/open_meteo.py` | Fetches and saves historical weather API responses. |
| `src/agrolens/loading/s3.py` | Uploads source files to Amazon S3. |
| `scripts/ingestion.py` | Coordinates the complete ingestion workflow and configures logging. |

## 3. Source Datasets

### 3.1 SRID Market Prices

- **Source file:** `Commodity prices _04.11.25.csv`
- **Dataset:** Current market prices.
- **Records:** 10,779.
- **Columns:** 13.
- **Date coverage:** April–October 2025.

The original CSV file is uploaded without modifying its contents.

### 3.2 WFP Historical Food Prices

- **Source file:** `wfp_food_prices_gha.csv`
- **Dataset:** Historical food prices.
- **Records:** 39,038.
- **Markets:** 44.
- **Date coverage:** 15 January 2006–15 July 2023.

The dataset provides historical market-price observations and geographic coordinates used in determining representative locations for the regional weather dataset.

### 3.3 FAOSTAT Agricultural Production

- **Source file:** `FAOSTAT_data_en_11-23-2026 .csv`
- **Dataset:** Agricultural production.
- **Records:** 1,152.
- **Date coverage:** 1961–2024.

The original dataset is retained, including its observation flags and flag descriptions. These will be considered during downstream data preparation.

### 3.4 Open-Meteo Historical Weather

Historical weather observations are retrieved through the Open-Meteo Archive API.

The following daily variables are requested:

- Mean temperature (`temperature_2m_mean`)
- Maximum temperature (`temperature_2m_max`)
- Minimum temperature (`temperature_2m_min`)
- Total precipitation (`precipitation_sum`)
- Maximum wind speed (`wind_speed_10m_max`)
- Weather code (`weather_code`)

The selected date range is **15 January 2006–31 October 2025**.

This period covers the available WFP historical price data and the SRID observation period.

## 4. Regional Weather Coverage

Weather observations are collected for ten administrative regions represented in the WFP dataset.

| Region | Latitude | Longitude |
|---|---:|---:|
| Ashanti | 6.7533 | -1.5533 |
| Brong Ahafo | 7.7767 | -1.5167 |
| Central | 5.1900 | -1.1300 |
| Eastern | 6.0800 | -0.2500 |
| Greater Accra | 5.5850 | -0.1200 |
| Northern | 9.4450 | -0.0730 |
| Upper East | 10.8233 | -0.7467 |
| Upper West | 10.3833 | -2.5633 |
| Volta | 7.6957 | 0.3457 |
| Western | 4.9300 | -1.7000 |

### Coordinate methodology

The coordinates were calculated using average latitude and longitude values from unique WFP market locations within each administrative region.

These coordinates serve as representative regional locations for retrieving rainfall and other weather observations.

They are approximations, not official regional centroids or measurements from individual farms. Consequently, regional weather observations should be interpreted as contextual indicators rather than exact weather conditions at specific agricultural production sites.

## 5. Amazon S3 Data Lake Structure

The raw datasets are stored in the S3 bucket:

`agrolens-data-lake-254212223627`

The ingestion process uses the following logical prefix structure:

```text
source=srid/
    dataset=market_prices/
        ingested_at=YYYY-MM-DD/

source=wfp/
    dataset=historical_prices/
        ingested_at=YYYY-MM-DD/

source=faostat/
    dataset=production/
        ingested_at=YYYY-MM-DD/

source=open_meteo/
    dataset=rainfall/
        ingested_at=YYYY-MM-DD/
```

The structure follows the data lake layout defined in ADR 0007.

S3 does not use conventional directories. These folder-like structures are logical prefixes within object keys.

### Object naming

Each uploaded object receives a timestamped filename.

Examples:

```text
srid_market_prices_20261128T200927298054.csv

wfp_historical_prices_20261128T201034358916.csv

faostat_production_20261128T201045926192.csv

open_meteo_rainfall_20261128T201201871926.json
```

Timestamped filenames prevent subsequent uploads from overwriting earlier objects when the same dataset is ingested more than once on the same day.

The S3 bucket's versioning configuration also provides an additional layer of protection for stored objects.

## 6. Raw Data Preservation

The ingestion layer does not perform analytical transformations.

For the three CSV datasets, the original files are uploaded directly to S3.

For Open-Meteo, the API response is saved locally in JSON format and then uploaded to S3.

No currency conversion, column renaming, missing-value treatment, deduplication, or schema standardisation is performed during this phase.

These operations are reserved for subsequent processing and transformation stages.

## 7. Configuration and Environment Variables

Sensitive configuration and environment-specific settings are managed through the `.env` file.

The ingestion process uses the following variables:

| Variable | Purpose |
|---|---|
| `S3_BUCKET` | Identifies the destination S3 bucket. |
| `AWS_PROFILE` | Selects the configured AWS CLI profile. |
| `WEATHER_START_DATE` | Defines the beginning of the historical weather period. |
| `WEATHER_END_DATE` | Defines the end of the historical weather period. |

The weather date range is configured as:

```env
WEATHER_START_DATE=2006-01-15
WEATHER_END_DATE=2025-10-31
```

AWS credentials are supplied through the configured AWS profile rather than hardcoded in the Python scripts.

The `.env` file is excluded from version control through `.gitignore`.

## 8. Logging and Error Handling

Python's built-in logging module is used to record ingestion activity.

The main ingestion script configures logging to:

- Display messages in the terminal.
- Save messages to `logs/ingestion.log`.

The logs capture important events, including:

- The start and completion of ingestion tasks.
- Source file checks.
- Weather API requests.
- Successful S3 uploads.
- Errors encountered during ingestion.

The source-specific functions also raise exceptions when required files are missing, empty, or when API requests and file operations fail.

This allows failures to be visible instead of silently ignored.

### API rate limiting

During testing, Open-Meteo returned an HTTP 429 response when requests were made too close together.

To reduce the likelihood of this happening during a full ingestion run, the main ingestion script includes a 60-second pause between regional weather requests.

## 9. Execution

From the project root directory, activate the project environment if applicable and run:

```bash
python scripts/ingestion.py
```

The script loads environment variables, configures logging, and starts the ingestion workflow.

The required Python dependencies are maintained in `requirements.txt`.

## 10. Verification and Results

The following checks were completed during this phase:

| Check | Result |
|---|---|
| Python module compilation | Passed |
| Source CSV existence checks | Passed |
| Source CSV non-empty checks | Passed |
| AWS profile and account verification | Passed |
| S3 bucket access verification | Passed |
| Open-Meteo API test | Passed |
| Controlled S3 upload tests | Passed |
| S3 object listing | Passed |

### Confirmed S3 uploads

The final S3 listing on 28 November 2026 confirmed the presence of:

| Source | Objects uploaded |
|---|---:|
| SRID | 1 |
| WFP | 1 |
| FAOSTAT | 1 |
| Open-Meteo | 10 |
| **Total** | **13** |

All ten regional weather JSON objects were present in the expected S3 prefix.

The three original CSV datasets were also present in their respective prefixes.

The ingestion modules and main script compiled successfully using:

```bash
python -m compileall scripts src/agrolens
```

No compilation errors were reported.

**Verification note:** The individual source ingestion functions and uploads were tested, and the complete S3 landing area was verified. The main script was syntax-checked but was not executed end-to-end after the controlled uploads, to avoid creating duplicate S3 objects.

## 11. Limitations and Considerations

- The SRID dataset covers a relatively short period compared with WFP historical data.
- The weather dataset uses representative regional coordinates rather than farm-level weather measurements.
- The weather observations provide contextual information and should not be interpreted as proof of a causal relationship between rainfall and market prices.
- API rate limits can interrupt weather ingestion. The current workflow includes a 60-second delay between regional requests, but it does not implement automatic retries.
- Raw data is retained separately from downstream transformation outputs to preserve source traceability.

## 12. Phase Outcome

Phase 5 established the raw ingestion layer for AgroLens.

Three static agricultural datasets and ten regional weather responses were successfully uploaded to the S3 data lake, producing 13 verified S3 objects.

The project now has a centralised raw landing area from which downstream validation, transformation, data modelling, and analytical workflows can proceed.