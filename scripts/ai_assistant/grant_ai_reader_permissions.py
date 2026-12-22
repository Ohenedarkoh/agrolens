
import time
import boto3


session = boto3.Session(
    profile_name="agrolens-terraform",
    region_name="eu-west-1"
)

client = session.client("redshift-data")

statements = [
    """
    GRANT USAGE ON SCHEMA analytics
    TO agrolens_ai_reader
    """,
    """
    GRANT SELECT FOR TABLES IN SCHEMA analytics
    TO agrolens_ai_reader
    """
]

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
            print("Permission granted successfully.")
            break

        if status in ["FAILED", "ABORTED"]:
            raise RuntimeError(
                f"Permission grant failed: {result.get('Error', 'Unknown error')}"
            )

        time.sleep(1)

print("AI reader permissions configured.")
