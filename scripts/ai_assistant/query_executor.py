
import os
import logging

import psycopg2
from dotenv import load_dotenv

try:
    from .sql_validator import validate_sql
except ImportError:
    from sql_validator import validate_sql


load_dotenv()

logger = logging.getLogger(__name__)

QUERY_TIMEOUT_MS = 30000
MAX_QUERY_ROWS = 500

REDSHIFT_HOST = os.getenv("REDSHIFT_HOST")
REDSHIFT_PORT = os.getenv("REDSHIFT_PORT", "5439")
REDSHIFT_DB = os.getenv("REDSHIFT_DB", "agrolens")

REDSHIFT_AI_USER = os.getenv("REDSHIFT_AI_USER")
REDSHIFT_AI_PASSWORD = os.getenv("REDSHIFT_AI_PASSWORD")


def get_redshift_connection():
    """
    Create a connection using the dedicated AI reader account.
    """

    if not REDSHIFT_HOST:
        raise ValueError("REDSHIFT_HOST is not configured.")

    if not REDSHIFT_AI_USER:
        raise ValueError("REDSHIFT_AI_USER is not configured.")

    if not REDSHIFT_AI_PASSWORD:
        raise ValueError("REDSHIFT_AI_PASSWORD is not configured.")

    connection = psycopg2.connect(
        host=REDSHIFT_HOST,
        port=REDSHIFT_PORT,
        dbname=REDSHIFT_DB,
        user=REDSHIFT_AI_USER,
        password=REDSHIFT_AI_PASSWORD,
        connect_timeout=10
    )

    return connection


def execute_query(sql):
    """
    Validate and execute SQL using the AI reader account.
    """

    is_valid, message = validate_sql(sql)

    if not is_valid:
        raise ValueError(f"SQL validation failed: {message}")

    connection = get_redshift_connection()

    try:
        cursor = connection.cursor()

        try:
            # Apply a 30-second statement timeout.
            cursor.execute(
                f"SET statement_timeout = {QUERY_TIMEOUT_MS}"
            )

            # Execute only SQL that passed validation.
            cursor.execute(sql)

            if cursor.description is None:
                raise ValueError("The query did not return a result set.")

            columns = [
                description[0]
                for description in cursor.description
            ]

            rows = cursor.fetchmany(MAX_QUERY_ROWS)

            results = [
                dict(zip(columns, row))
                for row in rows
            ]

            logger.info(
                "Query executed successfully. Returned %s rows.",
                len(results)
            )

            return {
                "columns": columns,
                "rows": results,
                "row_count": len(results)
            }

        finally:
            cursor.close()

    except psycopg2.Error:
        logger.exception("Redshift query execution failed.")
        raise RuntimeError("The database query could not be completed.")

    finally:
        connection.close()
