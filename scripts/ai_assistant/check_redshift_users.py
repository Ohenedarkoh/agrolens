import os

import boto3
import psycopg2
from dotenv import load_dotenv

load_dotenv()

aws_profile = os.getenv("AWS_PROFILE", "agrolens-terraform")
aws_region = os.getenv("AWS_DEFAULT_REGION", "eu-west-1")

workgroup = os.getenv("REDSHIFT_WORKGROUP", "agrolens-workgroup")
database = os.getenv("REDSHIFT_DATABASE", "agrolens")

host = os.getenv(
    "REDSHIFT_HOST",
    "agrolens-workgroup.254212223627.eu-west-1.redshift-serverless.amazonaws.com"
)
port = os.getenv("REDSHIFT_PORT", "5439")

session = boto3.Session(
    profile_name=aws_profile,
    region_name=aws_region
)

client = session.client("redshift-serverless")

credentials = client.get_credentials(
    workgroupName=workgroup,
    dbName=database
)

connection = psycopg2.connect(
    host=host,
    port=port,
    dbname=database,
    user=credentials["dbUser"],
    password=credentials["dbPassword"],
    sslmode="require",
    connect_timeout=15
)

try:
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT usename
            FROM pg_user
            ORDER BY usename;
        """)

        print("Existing Redshift users:")

        for row in cursor.fetchall():
            print("-", row[0])

finally:
    connection.close()