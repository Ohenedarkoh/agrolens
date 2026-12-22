
import pytest

from unittest.mock import MagicMock, patch

from scripts.ai_assistant import query_executor


def test_invalid_sql_is_rejected_before_connection():

    with patch.object(
        query_executor,
        "validate_sql",
        return_value=(False, "DROP statements are not allowed.")
    ):
        with patch.object(
            query_executor,
            "get_redshift_connection"
        ) as mock_connection:

            with pytest.raises(ValueError):
                query_executor.execute_query("DROP TABLE analytics.test")

            mock_connection.assert_not_called()


def test_valid_query_returns_results():

    mock_connection = MagicMock()
    mock_cursor = MagicMock()

    mock_connection.cursor.return_value = mock_cursor

    mock_cursor.description = [
        ("region",),
        ("avg_precipitation",)
    ]

    mock_cursor.fetchmany.return_value = [
        ("Ashanti", 5.2),
        ("Central", 4.8)
    ]

    with patch.object(
        query_executor,
        "validate_sql",
        return_value=(True, "SQL passed validation.")
    ):
        with patch.object(
            query_executor,
            "get_redshift_connection",
            return_value=mock_connection
        ):

            result = query_executor.execute_query(
                "SELECT region FROM analytics.fct_weather_daily LIMIT 500"
            )

    assert result["columns"] == ["region", "avg_precipitation"]
    assert result["row_count"] == 2
    assert result["rows"][0]["region"] == "Ashanti"

    mock_cursor.close.assert_called_once()
    mock_connection.close.assert_called_once()


def test_executor_limits_fetched_rows():

    mock_connection = MagicMock()
    mock_cursor = MagicMock()

    mock_connection.cursor.return_value = mock_cursor
    mock_cursor.description = [("region",)]

    mock_cursor.fetchmany.return_value = [
        ("Ashanti",)
    ]

    with patch.object(
        query_executor,
        "validate_sql",
        return_value=(True, "SQL passed validation.")
    ):
        with patch.object(
            query_executor,
            "get_redshift_connection",
            return_value=mock_connection
        ):

            query_executor.execute_query(
                "SELECT region FROM analytics.dim_region LIMIT 500"
            )

    mock_cursor.fetchmany.assert_called_once_with(500)


def test_database_error_closes_connection():

    mock_connection = MagicMock()
    mock_cursor = MagicMock()

    mock_connection.cursor.return_value = mock_cursor

    mock_cursor.execute.side_effect = [
        None,
        psycopg2_error()
    ]

    with patch.object(
        query_executor,
        "validate_sql",
        return_value=(True, "SQL passed validation.")
    ):
        with patch.object(
            query_executor,
            "get_redshift_connection",
            return_value=mock_connection
        ):

            with pytest.raises(RuntimeError):
                query_executor.execute_query(
                    "SELECT region FROM analytics.dim_region LIMIT 500"
                )

    mock_cursor.close.assert_called_once()
    mock_connection.close.assert_called_once()


def psycopg2_error():
    import psycopg2
    return psycopg2.OperationalError("Simulated database error")
