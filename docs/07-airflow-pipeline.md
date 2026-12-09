# Phase 7 — Airflow Ingestion and Pipeline Orchestration

**Project:** AgroLens  
**Phase:** 7  
**Status:** Completed  
**Environment:** Ubuntu 24.04 (WSL), Python 3.12, Apache Airflow 3.4.0  
**Cloud platform:** AWS (eu-west-1)  
**Data warehouse:** Amazon Redshift Serverless  
**Transformation tool:** dbt Core

---

## 1. Phase overview

The objective of Phase 7 was to move AgroLens from separately executed ingestion and loading scripts to an orchestrated data pipeline using Apache Airflow.

The pipeline brings together four agricultural datasets:

1. SRID market prices — current Ghana market-price data.
2. WFP food prices — historical market-price data.
3. FAOSTAT production — agricultural production statistics.
4. Open-Meteo rainfall — historical daily weather data for ten Ghanaian regions.

The pipeline uploads source data to Amazon S3, loads the data into raw tables in Amazon Redshift, and then executes dbt transformations to populate the analytics models.

Airflow coordinates these operations and manages their execution order.

The main deliverable of this phase was a successfully executed end-to-end DAG.

## 2. Architecture and data flow

The Phase 7 pipeline follows this sequence:

```text
             SOURCE DATA
                  |
       +----------+----------+
       |          |          |
      SRID       WFP       FAOSTAT
       |          |          |
       +----------+----------+
                  |
           Open-Meteo
                  |
                  v
          Apache Airflow
                  |
                  v
          Data preparation
                  |
                  v
             Amazon S3
                  |
                  v
       Amazon Redshift (raw)
                  |
                  v
             dbt build
                  |
                  v
       Amazon Redshift (analytics)
```

Airflow orchestrates the workflow. It does not replace the individual ingestion, loading, or transformation logic.

### Storage layout

The S3 data lake follows the partitioning convention established in ADR 0007:

```text
s3://agrolens-data-lake-254212223627/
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

This layout identifies the source, dataset, and ingestion date of each uploaded file.

The ingestion date represents when the data was processed and uploaded, not necessarily when the underlying observations were recorded.

## 3. Development environment

The Airflow environment was moved from the Windows-only Python setup to Ubuntu through Windows Subsystem for Linux (WSL).

This gave the project a dedicated Linux environment for running Airflow.

| Component | Configuration |
|---|---|
| Operating system | Ubuntu 24.04 (WSL) |
| Python | 3.12.3 |
| Airflow | 3.4.0 |
| Python environment | `~/airflow/airflow_venv` |
| Project directory | `/mnt/c/Users/DELL/Projects/agrolens` |
| DAG directory | `airflow/dags` |
| Airflow UI | `http://localhost:8080` |
| DAG ID | `agrolens_pipeline` |

### Activating the environment

Open Ubuntu/WSL and run:

```bash
cd /mnt/c/Users/DELL/Projects/agrolens

source ~/airflow/airflow_venv/bin/activate
```

The terminal prompt should show:

```text
(airflow_venv)
```

### Loading environment variables

The project uses a `.env` file for environment configuration.

The relevant settings include:

```env
AWS_PROFILE=agrolens-terraform
AWS_DEFAULT_REGION=eu-west-1

S3_BUCKET=agrolens-data-lake-254212223627

REDSHIFT_IAM_ROLE=arn:aws:iam::254212223627:role/agrolens-redshift-s3-access

WEATHER_START_DATE=2006-01-15
WEATHER_END_DATE=2025-10-31
```

Load these variables into the current Ubuntu terminal:

```bash
set -a
source .env
set +a
```

The `.env` file must remain outside version control.

**Important:** Redshift access uses temporary IAM credentials obtained through the Redshift Serverless API. A permanent `REDSHIFT_PASSWORD` is not required by the Phase 7 loader.

### AWS authentication

The project uses the AWS SSO profile:

```text
agrolens-terraform
```

If the AWS SSO session has expired, open Windows PowerShell and run:

```powershell
aws sso login --profile agrolens-terraform
```

Then return to Ubuntu/WSL.

The project uses AWS resources in:

```text
Region: eu-west-1
Redshift workgroup: agrolens-workgroup
Database: agrolens
```

## 4. Airflow DAG implementation

The DAG is located at:

```text
airflow/dags/agrolens_pipeline.py
```

Its identifier is:

```python
dag_id="agrolens_pipeline"
```

The DAG uses Airflow's TaskFlow API, including `@dag` and `@task`.

The tasks are connected through their dependencies, so downstream tasks receive the outputs of upstream tasks.

### Task 1 — `ingest_sources`

This task calls:

```python
run_ingestion()
```

The ingestion function coordinates the four source datasets.

For each source, it obtains the relevant file and uploads it to S3.

The function returns a dictionary containing:

- S3 keys for the uploaded source datasets.
- Paths to the existing local Open-Meteo JSON files.

The return value is important because Airflow uses it to pass information between tasks.

### Task 2 — `flatten_weather_task`

This task receives the weather JSON file paths returned by the ingestion task.

It calls the weather flattening script to convert the regional JSON files into one structured CSV.

The output is:

```text
data/processed/open_meteo_rainfall.csv
```

The resulting dataset contains 72,300 records.

### Task 3 — `upload_weather_csv`

The flattened weather CSV is uploaded to S3.

This is necessary because the Redshift COPY command reads the file from S3 rather than directly from the local project directory.

### Task 4 — `load_raw_tables`

This task calls:

```python
load_to_redshift(
    ingestion_result["s3_keys"],
    weather_s3_key
)
```

The loader obtains temporary Redshift credentials through:

```python
redshift_client.get_credentials(
    workgroupName="agrolens-workgroup",
    dbName="agrolens"
)
```

It connects to Redshift using `psycopg2`.

The four raw tables are loaded using Redshift COPY commands.

The loader first deletes the existing table contents and then copies the new data from S3.

The delete and COPY operations are handled in a transaction. If loading fails, the transaction is rolled back.

The target tables are:

```text
raw.srid_market_prices
raw.wfp_historical_prices
raw.fao_production
raw.open_meteo_rainfall
```

The SQL statements quote the schema and table identifiers:

```sql
DELETE FROM "raw"."srid_market_prices";
```

This was necessary to avoid the earlier SQL parsing issue involving the `raw` schema.

### Task 5 — `run_dbt_build`

The final task invokes dbt to build the analytics models.

The dbt project is located at:

```text
dbt_agrolens/
```

The models are materialized in the Redshift `analytics` schema.

The dbt execution is coordinated by Airflow after the raw loading task completes.

The dbt executable is invoked through the existing Windows Python installation using PowerShell, while Airflow itself runs in WSL.

This is an intentional distinction in the current development setup.

## 5. Open-Meteo ingestion: the reuse decision

One of the major issues encountered during Phase 7 involved the Open-Meteo archive API.

The original approach attempted to retrieve historical weather data during the Airflow run.

However, repeated requests encountered API rate limiting and later DNS resolution failures.

The errors included:

```text
HTTP 429
```

and:

```text
Temporary failure in name resolution
```

Repeatedly requesting the same historical weather data was unnecessary because the project already had the complete regional JSON files locally.

The ten existing files were therefore reused.

The files are stored under:

```text
data/weather_raw/
```

The regional folders are:

```text
ashanti/
brong_ahafo/
central/
eastern/
greater_accra/
northern/
upper_east/
upper_west/
volta/
western/
```

Each folder contains the historical weather JSON file covering:

```text
2006-01-15 to 2025-10-31
```

The ingestion function checks that the expected file exists before uploading it.

The implementation follows this general approach:

```python
if not weather_file.exists():
    raise FileNotFoundError(...)

logger.info(
    "Reusing existing weather data for %s.",
    region
)

weather_json_files.append(str(weather_file))
```

This avoids unnecessary API calls and allows the pipeline to continue using the previously collected data.

**Important distinction:** The successful Phase 7 run reused the existing weather files. It did not prove that the Open-Meteo API was fully accessible during that run.

## 6. SRID date-format issue and resolution

This was the main data-loading issue encountered during the final pipeline execution.

### The problem

The original SRID file is:

```text
data/Commodity prices _04.11.25.csv
```

Its `date` column uses:

```text
DD-MM-YYYY
```

For example:

```text
16-07-2025
```

However, the corresponding Redshift column is defined as:

```sql
date DATE
```

The initial Redshift COPY operation failed with:

```text
Load into table 'srid_market_prices' failed.
```

The Redshift system error details identified:

```text
column_name: date
error_code: 8001
error_message: Error converting text to date
```

The failure occurred because Redshift could not automatically interpret the source date format.

### Investigation

The source CSV contained 13 columns:

```text
region
district
date
Market
source
_geolocation
commodity
Price
market_day
Year
month
week
Type
```

The `market_day` field already used ISO date formatting, but the actual `date` field did not.

The Redshift table had 13 corresponding columns in the same order.

Therefore, the issue was not a column-order mismatch. It was specifically a date-format conversion issue.

### The solution

The original source file was preserved.

Instead of modifying the source data, `src/agrolens/ingestion/srid.py` was updated to prepare a separate CSV for ingestion.

The function:

1. Checks that the original SRID file exists.
2. Reads the source CSV.
3. Parses the `date` column using `%d-%m-%Y`.
4. Converts dates into `%Y-%m-%d`.
5. Preserves all original columns and their order.
6. Writes the transformed CSV to:

```text
data/processed/srid_market_prices.csv
```

The important conversion is:

```python
parsed_date = datetime.strptime(
    date_value, "%d-%m-%Y"
)

row["date"] = parsed_date.strftime("%Y-%m-%d")
```

The updated `get_srid_file()` returns the prepared file path.

This means the existing ingestion function can continue calling:

```python
srid_file = get_srid_file()
```

without requiring a separate change to the S3 uploader.

The next DAG run automatically uploaded the corrected CSV.

### Result

The SRID data loaded successfully into Redshift.

The original source CSV remains unchanged, and the transformed file is reproducible from the original source.

## 7. Redshift connectivity issue

Another issue occurred during the first attempts to load data into Redshift.

The connection initially timed out.

Investigation showed that the Redshift security group allowed access from an old public IP address.

The current public IP was different.

The security group was updated to allow TCP traffic on port:

```text
5439
```

from the current public IP.

After this change:

- The TCP connection succeeded.
- IAM credential retrieval succeeded.
- A direct PostgreSQL connection succeeded.
- The Airflow loading task progressed to the actual COPY operation.

This confirmed that the network issue had been resolved and that the subsequent failure was a data-format issue, not a connectivity issue.

**Operational note:** The security group was modified manually during troubleshooting. Its ingress configuration should be reviewed and reconciled with the Terraform configuration so that future Terraform applies do not remove the required access rule.

Also, the current public IP may change. If Redshift connections time out in a future session, check the security group before changing the application code.

## 8. Final execution results

The complete Airflow DAG was successfully executed after resolving the SRID date-format issue and reusing the existing Open-Meteo files.

The resulting Redshift raw tables contained the following records.

### Raw tables

| Table | Rows loaded |
|---|---:|
| `raw.srid_market_prices` | 10,779 |
| `raw.wfp_historical_prices` | 39,038 |
| `raw.fao_production` | 1,152 |
| `raw.open_meteo_rainfall` | 72,300 |
| **Total** | **123,269** |

All four raw table counts matched the expected source dataset counts.

### Analytics models

The dbt analytics tables contained:

| Model | Rows |
|---|---:|
| `analytics.dim_date` | 23,741 |
| `analytics.fct_prices_current` | 10,768 |
| `analytics.fct_prices_historical` | 39,038 |
| `analytics.fct_production` | 1,152 |
| `analytics.fct_weather_daily` | 72,300 |

These counts were queried directly from Redshift after the successful DAG execution.

The analytics models were populated successfully.

### The 11-row SRID difference

One difference remains worth documenting:

```text
Raw SRID records:              10,779
Current-price fact records:    10,768
Difference:                        11
```

This difference has not yet been investigated.

It should not automatically be treated as a pipeline failure. The fact model may apply filtering or transformation logic that excludes records.

When revisiting the project, inspect the SQL for `fct_prices_current` to identify exactly why those 11 records are excluded.

Do not change the model simply to force its row count to match the raw table.

## 9. Important project files

The following files are particularly important when revisiting Phase 7.

| File | Purpose |
|---|---|
| `airflow/dags/agrolens_pipeline.py` | Main Airflow DAG |
| `src/agrolens/ingestion/ingestion.py` | Coordinates source ingestion |
| `src/agrolens/ingestion/srid.py` | Validates and prepares SRID CSV |
| `src/agrolens/ingestion/open_meteo.py` | Open-Meteo ingestion logic |
| `scripts/flatten_weather.py` | Flattens regional weather JSON files |
| `src/agrolens/loading/s3.py` | Uploads data to S3 |
| `src/agrolens/loading/redshift.py` | Loads data into Redshift |
| `data/processed/srid_market_prices.csv` | Prepared SRID data |
| `data/processed/open_meteo_rainfall.csv` | Flattened weather data |
| `data/weather_raw/` | Existing regional weather JSON files |
| `dbt_agrolens/` | dbt project |

The original source datasets are stored in `data/`.

The `.env` file contains environment configuration and must not be committed.

## 10. How to resume the project

When returning to AgroLens, do not immediately start debugging or rerunning the pipeline.

First, restore the environment.

### Step 1 — Open Ubuntu/WSL

```bash
cd /mnt/c/Users/DELL/Projects/agrolens
```

### Step 2 — Activate the Airflow environment

```bash
source ~/airflow/airflow_venv/bin/activate
```

### Step 3 — Refresh AWS SSO if necessary

In Windows PowerShell:

```powershell
aws sso login --profile agrolens-terraform
```

### Step 4 — Load project variables

Back in Ubuntu:

```bash
set -a
source .env
set +a
```

### Step 5 — Start Airflow if it is not already running

Use the existing Airflow standalone setup:

```bash
airflow standalone
```

If Airflow is already running, do not start another instance.

Open:

```text
http://localhost:8080
```

Find:

```text
agrolens_pipeline
```

The completed DAG run can be inspected in the Airflow UI.

### Step 6 — Understand the existing weather-data approach

Before changing the weather ingestion logic, remember that the ten historical regional JSON files already exist locally.

The current Phase 7 implementation reuses them rather than fetching the entire historical dataset again.

Do not reintroduce unnecessary archive API requests without a specific reason.

### Step 7 — Understand the current SRID preparation logic

The original SRID CSV is not directly uploaded anymore.

The ingestion process prepares:

```text
data/processed/srid_market_prices.csv
```

before uploading it.

If this function is changed, preserve the ISO date conversion and original column ordering.

## 11. Outstanding items for a future session

Phase 7 is completed. The following items are improvements or follow-up work, not blockers to the successful pipeline run.

1. **Investigate the 11-row SRID difference.** Determine which records are excluded by `fct_prices_current` and document the reason.

2. **Reconcile the Redshift security group with Terraform.** Ensure the required inbound access configuration is represented in infrastructure code.

3. **Review Airflow and dbt execution portability.** Airflow runs in WSL, while the current dbt task invokes the Windows dbt executable through PowerShell. This works in the current development setup, but a more unified execution environment could simplify deployment later.

4. **Review ingestion behaviour for future data updates.** The current Redshift loader deletes and reloads the raw tables. This is a full-refresh approach, not incremental ingestion. Consider incremental loading only when there is a real requirement for it.

5. **Update the project documentation and architecture diagram** to reflect the completed Airflow orchestration and the actual S3-to-Redshift-to-dbt workflow.

These items should be addressed deliberately. There is no need to introduce additional infrastructure or technologies simply for the sake of complexity.

## 12. Final outcome

Phase 7 delivered an operational Airflow-orchestrated data pipeline for AgroLens.

The workflow successfully ingests four agricultural datasets, stores them in Amazon S3, loads 123,269 records into Redshift raw tables, and executes dbt transformations to populate the analytics layer.

The main technical challenges were:

- Open-Meteo API rate limiting and DNS failures.
- Redshift network access restrictions caused by a changed public IP.
- SRID date-format incompatibility during Redshift COPY.
- Passing ingestion outputs correctly between Airflow tasks.

The solutions involved reusing existing weather data, correcting network access, transforming SRID dates before upload, and ensuring that the ingestion function returned the expected task outputs.

**Phase 7 is complete.**

The next stage of AgroLens development can build on the populated Redshift analytics layer rather than revisiting the ingestion problems solved here.
