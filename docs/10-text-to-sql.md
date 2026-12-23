# Phase 10 – AI-Powered Text-to-SQL Assistant

## 1. Overview

Phase 10 introduced a natural-language interface for querying the AgroLens agricultural market intelligence warehouse.

The assistant allows users to ask questions about agricultural prices, production, and weather data in plain English. DeepSeek interprets the question and generates SQL, which is validated before being executed against Amazon Redshift.

The results are returned through a Streamlit interface, where users can inspect the generated SQL, view query results, and download the results as CSV.

**The implementation uses schema context and prompt instructions. It does not use Retrieval-Augmented Generation (RAG).**

## 2. Objectives

The objectives of this phase were to:

- Allow users to query the warehouse using natural language.
- Integrate DeepSeek for SQL generation.
- Validate generated SQL before execution.
- Restrict database access through a dedicated read-only user.
- Provide a simple interface for displaying query results.
- Protect the API with authentication.
- Add automated tests for the API, SQL validation, and query execution.

## 3. Architecture

The application follows this request flow:

1. A user enters a natural-language question in Streamlit.
2. Streamlit sends the question to the FastAPI backend.
3. FastAPI verifies the API key.
4. The DeepSeek API generates SQL using the AgroLens schema context.
5. SQLGlot validates the generated SQL.
6. The query executor connects to Amazon Redshift using the dedicated AI reader account.
7. Redshift executes the approved query.
8. The API returns the SQL and query results to Streamlit.
9. Streamlit displays the results in a table and provides a CSV download option.

### Architecture components

| Component | Technology | Responsibility |
|---|---|---|
| User interface | Streamlit | Accepts questions and displays results |
| API backend | FastAPI | Handles requests and authentication |
| AI model | DeepSeek Flash | Generates SQL from natural-language questions |
| Schema context | Python | Supplies warehouse metadata and query guidance |
| SQL validation | SQLGlot | Checks SQL structure, tables and columns |
| Query execution | Python / psycopg2 | Executes validated SQL |
| Data warehouse | Amazon Redshift | Stores and serves analytical data |

## 4. Implementation

### 4.1 DeepSeek integration

Implemented `scripts/ai_assistant/deepseek_client.py` to communicate with the DeepSeek API.

The client:

- Uses the DeepSeek Chat Completions endpoint.
- Reads the API key and model configuration from environment variables.
- Supplies schema context to guide SQL generation.
- Uses a request timeout.
- Instructs the model to generate SQL using documented warehouse tables and columns.

The API key is stored in the local `.env` file and is not committed to GitHub.

### 4.2 Warehouse schema context

Implemented `scripts/ai_assistant/schema_context.py`.

The schema context describes the analytical warehouse tables, their columns, relationships, and important query rules.

It covers:

- Current agricultural prices from SRID.
- Historical agricultural prices from WFP.
- Agricultural production data from FAOSTAT.
- Daily regional weather observations from Open-Meteo.
- Shared dimensions such as dates, commodities, regions, and markets.

Additional instructions address source-specific commodity labels, join relationships, and the distinction between regional weather observations and market-level prices.

Weather analysis is presented as an association rather than proof of causation.

### 4.3 FastAPI backend

Implemented `scripts/ai_assistant/api.py`.

The backend exposes:

- `GET /health` – checks API availability.
- `POST /query` – accepts natural-language questions and returns generated SQL and query results.

The query endpoint uses API-key authentication through the `X-API-Key` header.

The backend also handles common errors from SQL validation, DeepSeek requests, and database execution.

### 4.4 SQL validation

Implemented `scripts/ai_assistant/sql_validator.py` using SQLGlot.

The validator enforces the following rules:

- Only SELECT queries are accepted.
- Multiple SQL statements are rejected.
- Only approved warehouse tables and the expected schema are allowed.
- Table and column references are checked against allowlists.
- Queries must include a LIMIT clause.
- The maximum permitted result limit is 500 rows.

These checks help prevent unsafe or unsupported SQL from reaching the warehouse.

### 4.5 Read-only Redshift access

Created a dedicated Redshift user:

`agrolens_ai_reader`

The account was granted:

- USAGE on the analytics schema.
- SELECT access to tables in the analytics schema.

It does not have superuser or database-creation privileges.

The query executor uses this dedicated account rather than the warehouse administrator account.

Implemented:

- `scripts/ai_assistant/create_ai_reader.py`
- `scripts/ai_assistant/grant_ai_reader_permissions.py`
- `sql/create_ai_reader.sql`

### 4.6 Query execution

Implemented `scripts/ai_assistant/query_executor.py`.

The executor:

- Validates SQL before connecting to Redshift.
- Connects using the dedicated AI reader credentials.
- Applies a 30-second statement timeout.
- Retrieves a maximum of 500 rows.
- Logs execution outcomes.
- Closes database resources after execution.

### 4.7 Streamlit interface

Implemented `streamlit_app.py`.

The interface allows users to:

- Enter natural-language questions.
- Submit questions to the FastAPI backend.
- View returned query results in a table.
- Inspect the SQL generated by DeepSeek.
- See the number of returned rows.
- Download query results as CSV.

The interface uses a clean, responsive design consistent with the AgroLens project.

## 5. Security and reliability

The following controls were implemented:

| Area | Control |
|---|---|
| API authentication | API key verification |
| Credential management | Environment variables and `.env` |
| Database permissions | Dedicated non-administrator reader |
| SQL safety | SQLGlot validation and allowlists |
| Query size | Maximum 500 rows |
| Query execution | 30-second statement timeout |
| Connection | Database connection timeout |
| Error handling | Explicit handling of API and database failures |

These controls reduce the risk of unauthorized access and unsafe query execution.

## 6. Testing

Automated tests were implemented for the API, SQL validator, and query executor.

The completed test run:

**29 tests passed in 2.51 seconds.**

| Test module | Tests | Coverage |
|---|---:|---|
| `tests/test_ai_api.py` | 8 | API authentication, successful requests, and error handling |
| `tests/test_query_executor.py` | 4 | Query execution, row limits, and database errors |
| `tests/test_sql_validator.py` | 13 | SQL restrictions, table and column validation |
| Existing project tests | 4 | Ingestion functionality |
| **Total** | **29** | |

The assistant was also tested through the Streamlit interface with real warehouse queries.

Successful examples included:

- Comparing average maize prices across regions in 2025.
- Comparing maize varieties and prices by region.
- Generating SQL and returning results through the Streamlit interface.

## 7. Known limitations and follow-up work

### FAOSTAT production query

A natural-language question requesting Ghana's annual maize production between 2015 and 2024 returned zero rows.

The issue is likely related to differences between the commodity labels in the FAOSTAT data and the label assumed by the generated SQL.

This has been deliberately deferred to a separate GitHub pull request. It is not being changed as part of the completed Phase 10 implementation.

### Further improvements

Potential future improvements include:

- Better handling of ambiguous natural-language questions.
- More schema-aware SQL generation.
- Additional tested question examples.
- Improved feedback when a valid query returns no records.

## 8. Files created

| File | Purpose |
|---|---|
| `streamlit_app.py` | Streamlit user interface |
| `scripts/ai_assistant/api.py` | FastAPI application |
| `scripts/ai_assistant/deepseek_client.py` | DeepSeek API integration |
| `scripts/ai_assistant/schema_context.py` | Warehouse schema context |
| `scripts/ai_assistant/sql_validator.py` | SQL validation |
| `scripts/ai_assistant/query_executor.py` | Redshift query execution |
| `scripts/ai_assistant/create_ai_reader.py` | Dedicated database user creation |
| `scripts/ai_assistant/grant_ai_reader_permissions.py` | Database permission grants |
| `sql/create_ai_reader.sql` | SQL for reader account setup |
| `tests/test_ai_api.py` | API tests |
| `tests/test_query_executor.py` | Query executor tests |
| `tests/test_sql_validator.py` | SQL validator tests |
| `pytest.ini` | Pytest configuration |

## 9. Outcome

Phase 10 delivered a working AI-powered natural-language querying interface for the AgroLens data warehouse.

The implementation connects Streamlit, FastAPI, DeepSeek, SQLGlot, and Amazon Redshift into a single workflow.

The assistant successfully generated and executed analytical queries against the warehouse, with SQL validation, API authentication, and restricted database permissions.

The automated test suite completed successfully with 29 passing tests.

**Phase 10 status: Implementation and automated testing completed.**

Documentation and final repository verification are part of the project handover.