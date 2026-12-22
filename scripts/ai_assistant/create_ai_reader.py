
import os
import time
import boto3

from pathlib import Path
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(PROJECT_ROOT / ".env")

password = os.getenv("REDSHIFT_AI_PASSWORD")

if not password:
    raise ValueError("REDSHIFT_AI_PASSWORD is missing from .env")

if "'" in password or '"' in password or "\\" in password or "/" in password or "@" in password:
    raise ValueError("The Redshift password contains an unsupported character.")

sql_file = PROJECT_ROOT / "sql" / "create_ai_reader.sql"

sql_text = sql_file.read_text(encoding="utf-8")

sql_text = sql_text.replace(
    "REPLACE_WITH_YOUR_STRONG_PASSWORD",
    password
)

statements = [
    statement.strip()
    for statement in sql_text.split(";")
    if statement.strip()
]

session = boto3.Session(
    profile_name="agrolens-terraform",
    region_name="eu-west-1"
)

client = session.client("redshift-data")

for statement in statements:

    response = client.execute_statement(
        WorkgroupName="agrolens-workgroup",
        Database="agrolens",
        Sql=statement
    )

    statement_id = response["Id"]

    while True:
        result = client.describe_statement(Id=statement_id)
        status = result["Status"]

        if status == "FINISHED":
            print("SQL statement completed successfully.")
            break

        if status in ["FAILED", "ABORTED"]:
            raise RuntimeError(
                f"SQL statement failed: {result.get('Error', 'Unknown error')}"
            )

        time.sleep(1)

print("AI reader account setup completed.")
