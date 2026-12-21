
import sys
import subprocess
from datetime import datetime,timedelta
from pathlib import Path

from airflow.sdk import dag, task
from dotenv import load_dotenv


# Locate the AgroLens project root.
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Make the project modules available to Airflow.
sys.path.insert(0, str(PROJECT_ROOT))



@dag(
    dag_id="agrolens_pipeline",
    description="AgroLens agricultural data pipeline",
    start_date=datetime(2026, 1, 1),
    schedule=None,
    catchup=False,
    default_args={
        "retries": 2,
        "retry_delay": timedelta(minutes=5),
        "email": ["ohenedarkohfrank@gmail.com"],
        "email_on_failure": True,
        "email_on_retry": False,
    },    
    tags=["agrolens", "data-engineering"],
)
def agrolens_pipeline():

    @task
    def ingest_sources():
        # Load project environment variables before ingestion.
        load_dotenv(PROJECT_ROOT / ".env")

        # Import the existing ingestion function.
        from src.agrolens.ingestion.ingestion import run_ingestion

        # Run ingestion and return S3 keys and local weather file paths.
        return run_ingestion()

    ingestion_result = ingest_sources()

    @task
    def flatten_weather_task(ingestion_result):
        # Import the existing weather-flattening function.
        from scripts.flatten_weather import flatten_weather

        # Get the weather JSON files created during this run.
        weather_json_files = ingestion_result["weather_json_files"]

        # Combine the regional JSON files into one CSV.
        output_file = PROJECT_ROOT / "data/processed/open_meteo_rainfall.csv"

        return flatten_weather(weather_json_files, output_file)

    weather_csv = flatten_weather_task(ingestion_result)

    @task
    def upload_weather_csv(weather_csv):
        # Load environment variables for this Airflow task.
        load_dotenv(PROJECT_ROOT / ".env")

        # Import the shared S3 upload function.
        from src.agrolens.loading.s3 import upload_file_to_s3

        # Upload the flattened weather CSV.
        return upload_file_to_s3(
            weather_csv,
            "open_meteo",
            "rainfall"
        )

    weather_s3_key = upload_weather_csv(weather_csv)

    @task
    def load_raw_tables(ingestion_result, weather_s3_key):
        # Load environment variables for this Airflow task.
        load_dotenv(PROJECT_ROOT / ".env")

        # Import the Redshift loading function.
        from src.agrolens.loading.redshift import load_to_redshift

        # Load all four current-run S3 files into Redshift.
        load_to_redshift(
            ingestion_result["s3_keys"],
            weather_s3_key
        )

        return "Redshift raw tables loaded successfully."

    redshift_result = load_raw_tables(
        ingestion_result,
        weather_s3_key
    )

    @task
    def run_dbt_build(redshift_result):
        # Use the existing Windows dbt installation.
        # This avoids installing dbt again in the Airflow environment.
        dbt_command = (
            "& 'C:\\Users\\DELL\\AppData\\Local\\Programs\\Python\\"
            "Python313\\Scripts\\dbt.exe' build "
            "--project-dir 'C:\\Users\\DELL\\Projects\\agrolens\\dbt_agrolens' "
            "--profiles-dir 'C:\\Users\\DELL\\.dbt'; "
            "if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }"
        )

        # Run dbt build through Windows PowerShell.
        subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-Command",
                dbt_command
            ],
            check=True
        )

        return "dbt build completed successfully."

    run_dbt_build(redshift_result)


# Register the DAG with Airflow.
agrolens_pipeline()
