
import logging
import os

import boto3
import psycopg2

logger = logging.getLogger(__name__)


def load_to_redshift(s3_keys, weather_s3_key):
    """Load the four current-run S3 files into Redshift raw tables."""

    # AWS and Redshift configuration.
    aws_profile = os.getenv("AWS_PROFILE", "agrolens-terraform")
    aws_region = os.getenv("AWS_DEFAULT_REGION", "eu-west-1")

    redshift_host = os.getenv(
        "REDSHIFT_HOST",
        "agrolens-workgroup.254212223627.eu-west-1.redshift-serverless.amazonaws.com"
    )
    redshift_port = os.getenv("REDSHIFT_PORT", "5439")
    redshift_database = os.getenv("REDSHIFT_DATABASE", "agrolens")
    workgroup_name = os.getenv(
        "REDSHIFT_WORKGROUP", "agrolens-workgroup"
    )

    bucket_name = os.getenv("S3_BUCKET")
    iam_role = os.getenv("REDSHIFT_IAM_ROLE")

    # Check settings required for the S3 COPY operation.
    required_settings = {
        "S3_BUCKET": bucket_name,
        "REDSHIFT_IAM_ROLE": iam_role
    }

    missing_settings = [
        name for name, value in required_settings.items() if not value
    ]

    if missing_settings:
        raise ValueError(
            f"Missing environment settings: {', '.join(missing_settings)}"
        )

    # Create an AWS session using the configured SSO profile.
    session = boto3.Session(
        profile_name=aws_profile,
        region_name=aws_region
    )

    # Request temporary database credentials from Redshift Serverless.
    redshift_client = session.client("redshift-serverless")

    credentials = redshift_client.get_credentials(
        workgroupName=workgroup_name,
        dbName=redshift_database
    )

    # Connect using the temporary IAM credentials.
    connection = psycopg2.connect(
        host=redshift_host,
        port=redshift_port,
        dbname=redshift_database,
        user=credentials["dbUser"],
        password=credentials["dbPassword"],
        sslmode="require",
        connect_timeout=15
    )

    # Define the four current-run loading operations.
    load_jobs = [
        ("raw.srid_market_prices", s3_keys["srid"]),
        ("raw.wfp_historical_prices", s3_keys["wfp"]),
        ("raw.fao_production", s3_keys["faostat"]),
        ("raw.open_meteo_rainfall", weather_s3_key)
    ]

    try:
        with connection.cursor() as cursor:
            for table_name, s3_key in load_jobs:

                logger.info("Replacing data in %s.", table_name)

                schema_name, table = table_name.split(".", 1)
                cursor.execute(f'DELETE FROM "{schema_name}"."{table}"')

                copy_sql = f"""
                    COPY "{schema_name}"."{table}"
                    FROM 's3://{bucket_name}/{s3_key}'
                    IAM_ROLE '{iam_role}'
                    REGION '{aws_region}'
                    CSV
                    IGNOREHEADER 1
                    TIMEFORMAT 'auto'
                    DATEFORMAT 'auto'
                    EMPTYASNULL
                    BLANKSASNULL;
                """

                logger.info(
                    "Loading s3://%s/%s.", bucket_name, s3_key
                )

                cursor.execute(copy_sql)

        connection.commit()

        logger.info("All four Redshift raw tables loaded successfully.")

    except Exception:
        connection.rollback()
        logger.exception("Redshift loading failed.")
        raise

    finally:
        connection.close()
        logger.info("Redshift connection closed.")
