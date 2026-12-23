# AgroLens – Ghana Agricultural Market Intelligence Platform

AgroLens is an end-to-end data engineering and analytics project that brings together agricultural commodity prices, production statistics and weather observations to support market intelligence in Ghana.

The platform integrates historical and recent market-price datasets with agricultural production and rainfall data. It processes the data through an automated pipeline, stores it in an AWS data warehouse, transforms it into analytics-ready models with dbt, and makes the results accessible through Metabase dashboards and an AI-powered Text-to-SQL assistant.

The project demonstrates how modern data engineering tools can turn fragmented public datasets into a structured, queryable analytics platform.

---

## Table of Contents

- [Project Overview](#project-overview)
- [Problem Statement](#problem-statement)
- [Project Objectives](#project-objectives)
- [Architecture](#architecture)
- [Data Sources](#data-sources)
- [Technology Stack](#technology-stack)
- [Data Engineering Pipeline](#data-engineering-pipeline)
- [Data Warehouse and Transformation](#data-warehouse-and-transformation)
- [Analytics and Dashboards](#analytics-and-dashboards)
- [AI-Powered Text-to-SQL Assistant](#ai-powered-text-to-sql-assistant)
- [Data Quality and Testing](#data-quality-and-testing)
- [CI/CD and Monitoring](#cicd-and-monitoring)
- [Repository Structure](#repository-structure)
- [Running the AI Assistant Locally](#running-the-ai-assistant-locally)
- [Security Considerations](#security-considerations)
- [Limitations and Future Improvements](#limitations-and-future-improvements)
- [Project Documentation](#project-documentation)

---

## Project Overview

Agricultural markets are influenced by several interconnected factors, including commodity availability, regional market conditions, production patterns and weather.

However, information about these factors is often distributed across different datasets and sources.

AgroLens brings these datasets together in a cloud-based analytics environment.

The platform supports:

- Historical analysis of agricultural commodity prices.
- Exploration of more recent market-price observations.
- Analysis of agricultural production statistics.
- Exploration of historical rainfall patterns across Ghanaian regions.
- Comparison of market prices across regions and commodities.
- Natural-language questions against the analytics warehouse, with generated SQL and query results.

The project combines data engineering, cloud infrastructure, analytics engineering, business intelligence and applied AI.

## Problem Statement

Agricultural price, production and weather information is available through different public data sources, often with different structures, geographic coverage, time periods and levels of detail.

Working with these datasets independently makes it difficult to perform consistent analysis across multiple dimensions.

AgroLens addresses this challenge by building a repeatable data pipeline and a centralized analytical environment where information from different sources can be explored together.

## Project Objectives

1. Collect agricultural market, production and weather data from public sources.
2. Build a structured data lake on AWS S3.
3. Orchestrate ingestion and warehouse-loading processes with Apache Airflow.
4. Store raw datasets in Amazon Redshift Serverless.
5. Transform raw data into analytics-ready models using dbt.
6. Develop interactive Metabase dashboards.
7. Build a natural-language Text-to-SQL assistant for querying the warehouse.
8. Apply automated testing, CI/CD and cloud monitoring practices.

---

## Architecture

The AgroLens architecture follows a layered data engineering approach, from source ingestion to analytical consumption.

```mermaid
flowchart TD
    A["WFP Historical Prices"]
    B["SRID Market Prices"]
    C["FAOSTAT Production"]
    D["Open-Meteo Weather"]

    A --> E["Python Ingestion"]
    B --> E
    C --> E
    D --> E

    E --> F["AWS S3 Data Lake"]
    F --> G["Apache Airflow Orchestration"]
    G --> H["Amazon Redshift Serverless"]
    H --> I["dbt Transformations"]
    I --> J["Analytics Schema"]

    J --> K["Metabase Dashboards"]
    J --> L["FastAPI Text-to-SQL Backend"]

    M["Natural Language Question"] --> N["Streamlit Interface"]
    N --> L
    L --> O["DeepSeek SQL Generation"]
    O --> P["SQLGlot Validation"]
    P --> H
    H --> L
    L --> N
```

### Architecture flow

1. **Data ingestion:** Python scripts collect and prepare data from the different sources.
2. **Data lake:** Source datasets are stored in Amazon S3 using a structured partitioning convention.
3. **Orchestration:** Apache Airflow coordinates the ingestion and loading workflow.
4. **Data warehouse:** Amazon Redshift Serverless stores the raw datasets.
5. **Transformation:** dbt builds the analytical models in the warehouse.
6. **Business intelligence:** Metabase connects to the analytics schema to provide interactive dashboards.
7. **AI interface:** Streamlit sends natural-language questions to a FastAPI backend, which generates, validates and executes SQL against the warehouse.

---

## Data Sources

AgroLens integrates four primary datasets.

| Source | Description | Coverage |
|---|---|---|
| WFP | Historical agricultural commodity prices | 39,038 records, 2006–2023 |
| SRID | More recent Ghanaian market-price observations | 10,779 records, April–October 2025 |
| FAOSTAT | Agricultural production statistics | 1,152 records, 1961–2024 |
| Open-Meteo | Historical daily weather observations | 72,300 records across 10 regions |

### WFP – Historical Market Prices

The World Food Programme dataset provides the historical price baseline.

- 39,038 source records.
- 44 markets.
- Coverage from 2006 to 2023.
- Prices recorded in Ghanaian cedis.
- Includes geographic coordinates for markets.

### SRID – Recent Market Prices

The SRID dataset provides a more recent view of Ghanaian agricultural market prices.

- 10,779 source records.
- Coverage from April to October 2025.
- 13 source columns.
- Contains more recent market and commodity observations.

The source data required cleaning and standardization, including the treatment of missing market names.

### FAOSTAT – Agricultural Production

FAOSTAT provides longer-term agricultural production context.

- 1,152 records.
- Coverage from 1961 to 2024.
- Includes production observations and associated data-quality flags.

Original source flags are preserved to retain information about the reported observations.

### Open-Meteo – Weather Data

Open-Meteo provides historical weather observations used to explore rainfall patterns across Ghana.

- 72,300 flattened records.
- 10 Ghanaian regions.
- Coverage from January 2006 to October 2025.
- Includes daily precipitation observations.

Rainfall is used as an environmental indicator for exploratory analysis. Relationships between rainfall and agricultural prices should be interpreted as associations, not proof of causation.

---

## Technology Stack

| Area | Technologies |
|---|---|
| Programming | Python, SQL |
| Data ingestion | Python, pandas, REST APIs |
| Data lake | AWS S3 |
| Cloud infrastructure | AWS, Terraform |
| Data warehouse | Amazon Redshift Serverless |
| Orchestration | Apache Airflow |
| Analytics engineering | dbt |
| Business intelligence | Metabase |
| AI assistant | DeepSeek API, FastAPI, Streamlit |
| SQL validation | SQLGlot |
| Database connectivity | psycopg2 |
| Testing | pytest |
| CI/CD | GitHub Actions |
| Monitoring | Amazon CloudWatch |
| Version control | Git and GitHub |

---

## Data Engineering Pipeline

The pipeline is designed to move data from its original sources into a centralized analytical warehouse.

### 1. Ingestion

Python ingestion modules handle the collection and preparation of data from the four source systems.

The ingestion process includes:

- Reading and processing source data.
- Standardizing column names and data types.
- Handling missing and inconsistent values.
- Preparing structured outputs for storage.
- Uploading source data to Amazon S3.

### 2. Data Lake Storage

Amazon S3 provides the project's data lake storage layer.

The project uses a source-oriented partitioning convention:

```text
source=.../dataset=.../ingested_at=...
```

This structure separates datasets by source and ingestion date, making the stored data easier to organize and trace.

### 3. Orchestration

Apache Airflow coordinates the pipeline workflow.

The `agrolens_pipeline` DAG manages the ingestion and warehouse-loading process.

The workflow provides a repeatable way to execute the pipeline and inspect task outcomes.

### 4. Warehouse Loading

Amazon Redshift Serverless serves as the central analytical warehouse.

The source datasets are loaded into Redshift before being transformed into analytical models.

IAM-based authentication is used for the Redshift Serverless connection in the ingestion workflow.

---

## Data Warehouse and Transformation

AgroLens uses dbt to transform raw warehouse tables into analytics-ready models.

The dbt project is named `dbt_agrolens`, with analytical models organized in the `analytics` schema.

### Main analytical models

| Model | Purpose | Records |
|---|---|---:|
| `dim_date` | Shared date dimension | 23,741 |
| `fct_prices_current` | Recent market-price observations | 10,768 |
| `fct_prices_historical` | Historical market-price observations | 39,038 |
| `fct_production` | Agricultural production observations | 1,152 |
| `fct_weather_daily` | Daily regional weather observations | 72,300 |

The `dim_date` dimension covers 1961-01-01 to 2025-12-31.

Separating current and historical price facts preserves the different source coverage and observation periods rather than treating the datasets as interchangeable.

The dbt project completed with **37 passing tests**.

---

## Analytics and Dashboards

Metabase provides the business intelligence layer for exploring the data in the Redshift analytics schema.

Three main dashboards organize the analytical views.

### 1. Ghana Agricultural Market Overview

This dashboard focuses on more recent market-price observations.

It includes:

- Total markets tracked.
- Commodities tracked.
- Average price.
- Latest available observation date.
- Average price by commodity.
- Average price by region.
- Market-level price details.
- Top-priced market comparisons.
- Price ranges by commodity.

<details>
<summary>Dashboard screenshot</summary>

![AgroLens Agricultural Market Overview](docs/screenshots/agrolens-agricultural-overview.png)

</details>

### 2. Historical Price Analysis

This dashboard explores long-term agricultural price behaviour.

It includes:

- Historical price trends by commodity.
- Average historical price by commodity.
- Monthly price seasonality.
- Historical price comparisons by market.

<details>
<summary>Dashboard screenshot</summary>

![AgroLens Historical Price Analysis](docs/screenshots/agrolens-historical-price-analysis.png)

</details>

### 3. Weather and Production Insights

This dashboard brings together rainfall and agricultural production views.

It includes:

- Average annual rainfall by region.
- Annual rainfall trends by region.
- Agricultural production trends.
- Rainfall and commodity-price relationship exploration.

<details>
<summary>Dashboard screenshot</summary>

![AgroLens Weather and Production Insights](docs/screenshots/agrolens-weather-production-insights.png)

</details>

### Selected Business Insights

The dashboard review produced several observations worth investigating further.

**Regional differences in maize prices**

The 2025 Text-to-SQL query returned 14 regional results. Among the values visible in the screenshot:

| Region | Average price displayed |
|---|---:|
| Greater Accra | 12.1955 |
| Ashanti | 11.4291 |
| Oti | 6.9988 |
| Eastern | 6.8303 |
| North East | 4.6016 |

Greater Accra and Ashanti show higher displayed average maize-price values than North East in this query.

The dashboard does not clearly display the price unit, so these figures should be interpreted in the context of the underlying warehouse data rather than presented as fully labelled monetary values.

**Differences in market and commodity coverage**

The historical dashboard displays 44 markets and 26 commodities, while the recent market overview displays 55 markets and 76 commodities.

This highlights the importance of retaining separate historical and current analytical datasets, with their different coverage and observation periods.

**Rainfall varies across regions**

The rainfall dashboards show differences in average annual rainfall across Ghanaian regions, as well as substantial variation between years.

These observations provide environmental context for further agricultural market analysis.

**Price seasonality deserves further investigation**

The historical monthly seasonality chart displays a visible mid-year peak around June and July, followed by lower values later in the year.

The chart's aggregation and units should be confirmed before interpreting the magnitude as a change in individual commodity prices.

**Interpreting production trends**

The production dashboard provides a way to explore long-term agricultural production patterns. Crop-specific findings should be checked against the underlying FAOSTAT model and chart query before being used as definitive conclusions.

### Analytical interpretation

AgroLens allows market analysts to examine price differences alongside historical production and rainfall information.

These views can help identify unusual market observations, regional differences and areas that deserve further investigation.

They do not independently establish why prices changed or prove that rainfall or production caused a particular market outcome.

---

## AI-Powered Text-to-SQL Assistant

AgroLens includes a natural-language interface that allows users to ask questions about the analytical warehouse without manually writing SQL.

The interface uses Streamlit, while a FastAPI backend manages question processing and query execution.

DeepSeek Flash generates SQL using schema information and contextual guidance supplied in the prompt. The generated query is then validated before execution.

**The implementation uses schema context and prompt engineering; it does not implement a Retrieval-Augmented Generation (RAG) pipeline.**

### How it works

1. The user submits a natural-language question through Streamlit.
2. Streamlit sends the request to the FastAPI backend.
3. DeepSeek generates a SQL query using the supplied warehouse schema context.
4. SQLGlot validates the generated SQL.
5. The validated query is executed against Amazon Redshift.
6. The query results and generated SQL are returned to the Streamlit interface.

### Architecture and security

The assistant includes:

- API-key authentication using an `X-API-Key` header.
- SQL validation before execution.
- A dedicated Redshift reader account, `agrolens_ai_reader`.
- Read-only permissions for approved analytics tables.
- A 30-second statement timeout.
- A 10-second database connection timeout.
- A maximum result limit of 500 rows.
- CSV download functionality in the interface.

### Interface screenshot

![AgroLens Text-to-SQL Interface](docs/screenshots/agrolens-streamlit-interface.png)

### Example question

> What were the average maize prices across Ghanaian regions in 2025?

The assistant generates SQL against the current-price fact table and date dimension, then returns the results in a tabular format.

![AgroLens Text-to-SQL Results](docs/screenshots/agrolens-text-to-sql-results.png)

The interface also allows users to inspect the generated SQL.

![AgroLens Generated SQL](docs/screenshots/agrolens-generated-sql.png)

This provides transparency into how natural-language questions are translated into database queries.

---

## Data Quality and Testing

Data quality is addressed at multiple stages of the project.

### Data preparation

The ingestion and preparation workflows handle issues such as:

- Missing values.
- Duplicate observations.
- Inconsistent naming.
- Data type standardization.
- Referential integrity.
- Source-specific differences in coverage and structure.

### Automated testing

The project uses pytest for Python testing and dbt tests for warehouse-model validation.

The latest recorded Python test run completed with:

**29 tests passed.**

The dbt project completed with:

**37 tests passed.**

The AI assistant tests cover API behaviour, SQL validation and query execution.

---

## CI/CD and Monitoring

GitHub Actions is used to automate project checks.

The CI workflow has been pushed to GitHub and a successful run was recorded.

AWS CloudWatch is used for infrastructure monitoring and alerting.

The project also includes AWS budget monitoring and usage controls to help manage cloud costs during development.

Email notification integration was deferred and is not presented as a completed feature.

---

## Repository Structure

The repository is organized by project responsibility.

```text
agrolens/
│
├── airflow/
│   └── dags/
│
├── config/
│
├── data/
│
├── dbt_agrolens/
│
├── docker/
│
├── docs/
│   ├── decisions/
│   └── screenshots/
│
├── logs/
├── metabase/
├── notebooks/
│
├── scripts/
│   └── ai_assistant/
│
├── sql/
│
├── src/
│   └── agrolens/
│
├── terraform/
│
├── tests/
│
├── streamlit_app.py
├── requirements.txt
├── pytest.ini
└── README.md
```

---

## Running the AI Assistant Locally

The following instructions start the Streamlit interface and FastAPI backend.

### Prerequisites

- Python installed.
- Access to the AgroLens project repository.
- Required Python packages installed.
- Valid environment configuration.
- Network access and credentials for the Redshift warehouse.
- A valid DeepSeek API key.

### 1. Clone the repository

```bash
git clone <repository-url>
cd agrolens
```

### 2. Install dependencies

Create and activate a Python virtual environment, then install the project dependencies.

```bash
python -m venv .venv
```

On Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Copy `.env.example` to `.env` and populate the required values.

Keep API keys, database credentials and other secrets out of version control.

### 4. Start the FastAPI backend

Open a terminal from the project root:

```bash
python -m uvicorn scripts.ai_assistant.api:app --host 127.0.0.1 --port 8000 --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

### 5. Start the Streamlit interface

Open a second terminal from the project root:

```bash
python -m streamlit run streamlit_app.py
```

Streamlit will normally be available at:

```text
http://localhost:8501
```

Both services must be running for the complete Text-to-SQL workflow.

### Running tests

From the project root:

```bash
python -m pytest -v
```

---

## Security Considerations

Security was considered throughout the project, particularly for database access and AI-generated SQL.

- Secrets are stored in environment variables rather than committed to Git.
- The AI API requires an API key.
- Generated SQL is validated before execution.
- The assistant uses a dedicated read-only Redshift user.
- Query execution is restricted by a statement timeout and result-row limit.
- Infrastructure access is managed through AWS identity and permissions.

The Text-to-SQL assistant is intended for controlled analytical access, not unrestricted database administration.

---

## Limitations and Future Improvements

The project has several areas for further improvement.

### Data and analytical limitations

- WFP and SRID datasets have different market and commodity coverage, observation periods and potentially different units. They should not be treated as directly interchangeable without further standardization.
- The weather dataset provides rainfall context, but observed associations do not establish causal relationships with agricultural prices.
- Some dashboard charts require clearer axis labels, units and date-card formatting.
- Some dashboard result views require additional presentation checks.

### Text-to-SQL limitations

- AI-generated SQL can misunderstand commodity names or source-specific labels.
- Some FAOSTAT production questions may return zero rows because of commodity-label mismatches. This has been deferred for a separate improvement.
- More extensive query evaluation and semantic guidance would improve reliability.

### Potential future improvements

- Improve commodity-name standardization across sources.
- Expand analytical tests and data-quality monitoring.
- Improve dashboard labelling and metric definitions.
- Add more robust Text-to-SQL evaluation examples.
- Improve query performance and error handling.
- Extend the analytical layer with additional agricultural datasets.

---

## Project Documentation

Additional technical documentation is available in the `docs/` directory.

| Document | Description |
|---|---|
| [Data Modelling Architecture](docs/02-data-modelling-architecture.md) | Data modelling and architecture decisions |
| [AWS Infrastructure](docs/04-aws-infrastructure.md) | Cloud infrastructure |
| [Data Ingestion](docs/05-data-ingestion.md) | Source ingestion and preparation |
| [dbt Transformations](docs/06-dbt-transformations.md) | Warehouse transformation models |
| [Airflow Pipeline](docs/07-airflow-pipeline.md) | Pipeline orchestration |
| [Analytics](docs/08-analytics.md) | Business intelligence and analytics |
| [CI/CD and Monitoring](docs/09-cicd-monitoring.md) | Automated checks and monitoring |
| [Architecture Decisions](docs/decisions/) | Architecture Decision Records |

---

## Conclusion

AgroLens demonstrates an end-to-end data engineering workflow built around a practical agricultural market intelligence use case.

It combines multi-source data ingestion, cloud storage, workflow orchestration, warehouse modelling, business intelligence and an AI-powered natural-language SQL interface.

Beyond building a functioning analytical platform, the project highlights the importance of data quality, source consistency, controlled database access, testing and responsible interpretation of analytical results.