
from fastapi.testclient import TestClient

from scripts.ai_assistant.api import app
import scripts.ai_assistant.api as api


# Create a test client without starting a real server.
client = TestClient(app)

# Use a test-only key; never use the real .env key in tests.
TEST_API_KEY = "agrolens-test-api-key"
AUTH_HEADERS = {"X-API-Key": TEST_API_KEY}

# Set the expected key for this test module.
api.AGROLENS_API_KEY = TEST_API_KEY


def test_health_endpoint():
    # Health checks should remain publicly accessible.
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_query_endpoint_requires_api_key():
    # Requests without a key must be rejected.
    response = client.post(
        "/query",
        json={"question": "Show average rainfall"}
    )

    assert response.status_code == 401


def test_query_endpoint_rejects_invalid_api_key():
    # Requests with an incorrect key must be rejected.
    response = client.post(
        "/query",
        json={"question": "Show average rainfall"},
        headers={"X-API-Key": "wrong-key"}
    )

    assert response.status_code == 401


def test_query_endpoint_success(monkeypatch):
    # Replace DeepSeek with a predictable SQL response.
    def mock_generate_sql(question):
        return "SELECT region FROM analytics.fct_weather_daily LIMIT 500"

    # Replace Redshift with predictable test results.
    def mock_execute_query(sql):
        return {
            "columns": ["region"],
            "rows": [{"region": "volta"}],
            "row_count": 1
        }

    monkeypatch.setattr(api, "generate_sql", mock_generate_sql)
    monkeypatch.setattr(api, "execute_query", mock_execute_query)

    # Submit an authenticated question.
    response = client.post(
        "/query",
        json={"question": "Show me the regions"},
        headers=AUTH_HEADERS
    )

    assert response.status_code == 200
    assert response.json()["row_count"] == 1
    assert response.json()["rows"][0]["region"] == "volta"


def test_query_endpoint_rejects_invalid_sql(monkeypatch):
    # Simulate DeepSeek returning a destructive SQL statement.
    monkeypatch.setattr(
        api,
        "generate_sql",
        lambda question: "DROP TABLE analytics.fct_weather_daily"
    )

    # Submit an authenticated question that produces unsafe SQL.
    response = client.post(
        "/query",
        json={"question": "Delete the weather table"},
        headers=AUTH_HEADERS
    )

    assert response.status_code == 400


def test_query_endpoint_rejects_empty_question():
    # Submit an empty question with a valid API key.
    response = client.post(
        "/query",
        json={"question": ""},
        headers=AUTH_HEADERS
    )

    assert response.status_code == 422


def test_query_endpoint_handles_deepseek_failure(monkeypatch):
    # Simulate a DeepSeek communication failure.
    def mock_generate_sql(question):
        raise api.requests.RequestException("Connection failed")

    monkeypatch.setattr(api, "generate_sql", mock_generate_sql)

    response = client.post(
        "/query",
        json={"question": "Show average rainfall"},
        headers=AUTH_HEADERS
    )

    assert response.status_code == 502


def test_query_endpoint_handles_database_failure(monkeypatch):
    # Simulate successful SQL generation.
    monkeypatch.setattr(
        api,
        "generate_sql",
        lambda question: "SELECT region FROM analytics.fct_weather_daily LIMIT 500"
    )

    # Simulate a Redshift execution failure.
    def mock_execute_query(sql):
        raise RuntimeError("Database unavailable")

    monkeypatch.setattr(api, "execute_query", mock_execute_query)

    response = client.post(
        "/query",
        json={"question": "Show me the regions"},
        headers=AUTH_HEADERS
    )

    assert response.status_code == 500
