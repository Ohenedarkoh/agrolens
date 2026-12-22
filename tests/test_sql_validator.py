
from scripts.ai_assistant.sql_validator import validate_sql


def test_valid_select():
    sql = """
    SELECT region, AVG(precipitation_mm)
    FROM analytics.fct_weather_daily
    GROUP BY region
    LIMIT 500
    """

    is_valid, message = validate_sql(sql)

    assert is_valid is True


def test_drop_statement_is_rejected():
    sql = "DROP TABLE analytics.fct_weather_daily"

    is_valid, message = validate_sql(sql)

    assert is_valid is False


def test_delete_statement_is_rejected():
    sql = "DELETE FROM analytics.fct_weather_daily"

    is_valid, message = validate_sql(sql)

    assert is_valid is False


def test_unapproved_table_is_rejected():
    sql = "SELECT * FROM analytics.customers"

    is_valid, message = validate_sql(sql)

    assert is_valid is False


def test_wrong_schema_is_rejected():
    sql = "SELECT * FROM public.fct_weather_daily"

    is_valid, message = validate_sql(sql)

    assert is_valid is False


def test_multiple_statements_are_rejected():
    sql = """
        SELECT * FROM analytics.fct_weather_daily;
        DROP TABLE analytics.fct_weather_daily
    """

    is_valid, message = validate_sql(sql)

    assert is_valid is False


def test_query_without_limit_is_rejected():
    sql = """
        SELECT region
        FROM analytics.fct_weather_daily
    """

    is_valid, message = validate_sql(sql)

    assert is_valid is False


def test_query_over_500_rows_is_rejected():
    sql = """
        SELECT region
        FROM analytics.fct_weather_daily
        LIMIT 1000
    """

    is_valid, message = validate_sql(sql)

    assert is_valid is False


def test_query_with_limit_of_500_is_accepted():
    sql = """
        SELECT region
        FROM analytics.fct_weather_daily
        LIMIT 500
    """

    is_valid, message = validate_sql(sql)

    assert is_valid is True

def test_valid_column_is_accepted():
    sql = """
        SELECT region, precipitation_mm
        FROM analytics.fct_weather_daily
        LIMIT 100
    """

    is_valid, message = validate_sql(sql)

    assert is_valid is True


def test_invalid_column_is_rejected():
    sql = """
        SELECT imaginary_column
        FROM analytics.fct_weather_daily
        LIMIT 100
    """

    is_valid, message = validate_sql(sql)

    assert is_valid is False

def test_valid_join_is_accepted():
    sql = """
        SELECT
            w.region,
            d.year,
            AVG(w.precipitation_mm) AS avg_rainfall
        FROM analytics.fct_weather_daily AS w
        JOIN analytics.dim_date AS d
            ON w.date_key = d.date_key
        GROUP BY w.region, d.year
        LIMIT 100
    """

    is_valid, message = validate_sql(sql)

    assert is_valid is True, message

def test_invalid_join_column_is_rejected():
    sql = """
        SELECT
            w.region,
            d.imaginary_column
        FROM analytics.fct_weather_daily AS w
        JOIN analytics.dim_date AS d
            ON w.date_key = d.date_key
        LIMIT 100
    """

    is_valid, message = validate_sql(sql)

    assert is_valid is False