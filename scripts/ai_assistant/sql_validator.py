
import sqlglot
from sqlglot import exp
from sqlglot.optimizer.qualify import qualify


# Only these AgroLens tables are allowed.
ALLOWED_TABLES = {
    "fct_prices_current",
    "fct_prices_historical",
    "fct_production",
    "fct_weather_daily",
    "dim_date",
    "dim_commodity",
    "dim_region",
    "dim_market",
}



TABLE_COLUMNS = {
    "fct_prices_current": {
        "date_key", "commodity_key", "region_key", "market_key",
        "source_name", "price_date", "region", "district", "market",
        "commodity", "price", "price_type", "market_day",
        "price_source", "year", "month", "week"
    },

    "fct_prices_historical": {
        "date_key", "commodity_key", "region_key", "market_key",
        "price_date", "source_name", "region", "district", "market",
        "commodity", "price", "usd_price", "currency", "unit",
        "price_type", "price_flag", "market_id", "latitude", "longitude"
    },

    "fct_production": {
        "date_key", "commodity_key", "region_key", "source_name",
        "country_or_area", "year", "commodity", "element", "unit",
        "production_value", "flag", "flag_description", "note"
    },

    "fct_weather_daily": {
        "date_key", "region_key", "source_name", "region",
        "weather_date", "temperature_mean", "temperature_max",
        "temperature_min", "precipitation_mm", "wind_speed_max",
        "weather_code"
    },

    "dim_date": {
        "date_key", "full_date", "year", "quarter", "month",
        "month_name", "day_of_month", "day_of_week", "day_name",
        "is_weekend", "month_start_date", "quarter_start_date",
        "year_start_date"
    },

    "dim_commodity": {
        "commodity_key", "source_name", "source_commodity"
    },

    "dim_region": {
        "region_key", "source_name", "source_region"
    },

    "dim_market": {
        "market_key", "source_name", "source_region", "district",
        "market", "market_id", "latitude", "longitude"
    }
}



MAX_QUERY_ROWS= 500


def get_sqlglot_schema():
    """
    Convert our table column allowlist into SQLGlot schema format.
    """

    schema = {
        "analytics": {}
    }

    for table_name, columns in TABLE_COLUMNS.items():
        schema["analytics"][table_name] = {
            column: "UNKNOWN" for column in columns
        }

    return schema


def validate_sql(sql):
    """
    Check whether generated SQL follows basic safety rules.
    """

    try:
        # Parse SQL using Amazon Redshift syntax.
        statements = sqlglot.parse(sql, read="redshift")

        # Reject empty or multiple SQL statements.
        if len(statements) != 1 or statements[0] is None:
            return False, "Only one SQL statement is allowed."

        query = statements[0]
                # Require a LIMIT clause.
        limit = query.args.get("limit")

        if limit is None:
            return False, "A LIMIT clause is required."

        # Check the maximum number of rows.
        limit_value = limit.expression

        if not isinstance(limit_value, exp.Literal):
            return False, "LIMIT must be a fixed number."

        if not limit_value.is_int:
            return False, "LIMIT must be an integer."

        if int(limit_value.this) > MAX_QUERY_ROWS:
            return False, f"LIMIT cannot exceed {MAX_QUERY_ROWS} rows."

        if int(limit_value.this) < 1:
            return False, "LIMIT must be at least 1."

        # Allow SELECT queries only.
        if not isinstance(query, exp.Select):
            return False, "Only SELECT queries are allowed."

        # Check every referenced table.
        for table in query.find_all(exp.Table):
            table_name = table.name.lower()
            schema_name = table.db.lower()

            if table_name not in ALLOWED_TABLES:
                return False, f"Table not allowed: {table_name}"

            if schema_name != "analytics":
                return False, "Only the analytics schema is allowed."
                # Validate column references against our schema.
        try:
            qualify(
                query.copy(),
                dialect="redshift",
                schema=get_sqlglot_schema(),
                validate_qualify_columns=True
            )

        except sqlglot.errors.SqlglotError:
            return False, "Query contains invalid or unresolvable columns."

        return True, "SQL passed basic validation."

    except sqlglot.errors.ParseError:
        return False, "SQL syntax could not be parsed."


if __name__ == "__main__":

    test_queries = {
        "Valid SELECT": """
            SELECT region, AVG(precipitation_mm)
            FROM analytics.fct_weather_daily
            GROUP BY region
        """,

        "DROP TABLE": """
            DROP TABLE analytics.fct_weather_daily
        """,

        "DELETE statement": """
            DELETE FROM analytics.fct_weather_daily
        """,

        "Unapproved table": """
            SELECT * FROM analytics.customers
        """,

        "Wrong schema": """
            SELECT * FROM public.fct_weather_daily
        """,

        "Multiple statements": """
            SELECT * FROM analytics.fct_weather_daily;
            DROP TABLE analytics.fct_weather_daily
        """
    }

    for test_name, query in test_queries.items():
        is_valid, message = validate_sql(query)

        print(f"\nTest: {test_name}")
        print(f"Valid: {is_valid}")
        print(f"Message: {message}")