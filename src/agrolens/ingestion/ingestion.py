import logging
import os
import time
from pathlib import Path

from dotenv import load_dotenv

# Import the source-specific ingestion functions.
from src.agrolens.ingestion.srid import get_srid_file
from src.agrolens.ingestion.wfp import get_wfp_file
from src.agrolens.ingestion.faostat import get_faostat_file


# Import the shared S3 uploader.
from src.agrolens.loading.s3 import upload_file_to_s3


def configure_logging():
    """Set up logging for the entire ingestion process."""

    # Create the logs folder if it does not exist.
    log_folder = Path("logs")
    log_folder.mkdir(parents=True, exist_ok=True)

    # Configure logging once for all imported modules.
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            # Display messages in the terminal.
            logging.StreamHandler(),

            # Save messages to a log file.
            logging.FileHandler(
                log_folder / "ingestion.log",
                encoding="utf-8"
            )
        ]
    )


def run_ingestion():
    """Run the ingestion process for all AgroLens data sources."""

    logger = logging.getLogger(__name__)

    logger.info("Starting AgroLens data ingestion.")

    # Store the S3 keys and local weather files created during this run.
    # Airflow will use these values in the downstream tasks.
    s3_keys = {}
    weather_json_files = []

    # 1. SRID MARKET PRICES


    logger.info("Starting SRID ingestion.")

    srid_file = get_srid_file()

    srid_s3_key = upload_file_to_s3(
        srid_file,
        "srid",
        "market_prices"
    )

    s3_keys["srid"] = srid_s3_key

    logger.info("SRID ingestion completed.")

    
    # 2. WFP HISTORICAL MARKET PRICES
  

    logger.info("Starting WFP ingestion.")

    wfp_file = get_wfp_file()

    wfp_s3_key = upload_file_to_s3(
        wfp_file,
        "wfp",
        "historical_prices"
    )

    s3_keys["wfp"] = wfp_s3_key

    logger.info("WFP ingestion completed.")

    
    # 3. FAOSTAT PRODUCTION DATA
   

    logger.info("Starting FAOSTAT ingestion.")

    faostat_file = get_faostat_file()

    faostat_s3_key = upload_file_to_s3(
        faostat_file,
        "faostat",
        "production"
    )

    s3_keys["faostat"] = faostat_s3_key

    logger.info("FAOSTAT ingestion completed.")

    # 4. OPEN-METEO WEATHER DATA
    

    logger.info("Starting Open-Meteo ingestion.")

    # Read the weather date range from the environment.
    # Set these values in your .env file based on the
    # date range agreed for the AgroLens weather dataset.
    start_date = os.getenv("WEATHER_START_DATE")
    end_date = os.getenv("WEATHER_END_DATE")

    if not start_date or not end_date:
        raise ValueError(
            "WEATHER_START_DATE and WEATHER_END_DATE "
            "must be set in the .env file."
        )


    # Representative coordinates for the 10 regions covered by WFP.
    # Coordinates are averages calculated from unique WFP market locations.
    # They approximate regional rainfall and are not exact farm locations.    
    weather_locations = [
        {
            "region": "ASHANTI",
            "latitude": 6.7533,
            "longitude": -1.5533
        },
        {
            "region": "BRONG AHAFO",
            "latitude": 7.7767,
            "longitude": -1.5167
        },
        {
            "region": "CENTRAL",
            "latitude": 5.1900,
            "longitude": -1.1300
        },
        {
            "region": "EASTERN",
            "latitude": 6.0800,
            "longitude": -0.2500
        },
        {
            "region": "GREATER ACCRA",
            "latitude": 5.5850,
            "longitude": -0.1200
        },
        {
            "region": "NORTHERN",
            "latitude": 9.4450,
            "longitude": -0.0730
        },
        {
            "region": "UPPER EAST",
            "latitude": 10.8233,
            "longitude": -0.7467
        },
        {
            "region": "UPPER WEST",
            "latitude": 10.3833,
            "longitude": -2.5633
        },
        {
            "region": "VOLTA",
            "latitude": 7.6957,
            "longitude": 0.3457
        },
        {
            "region": "WESTERN",
            "latitude": 4.9300,
            "longitude": -1.7000
        }
    ]


    # Fetch, save and upload weather data for each location.
    # Reuse the existing local weather JSON files.
    # This avoids unnecessary Open-Meteo API requests.
    for location in weather_locations:
        region = location["region"]

        # Convert the region name to match the local folder name.
        region_folder = region.lower().replace(" ", "_")

        weather_file = (
            Path("data/weather_raw")
            / region_folder
            / f"{start_date}_{end_date}.json"
        )

        if not weather_file.exists():
            raise FileNotFoundError(
                f"Existing weather file not found: {weather_file}"
            )

        logger.info("Reusing existing weather data for %s.", region)

        # Keep the local JSON path for the flattening task.
        weather_json_files.append(str(weather_file))

        # Upload the existing JSON file to S3.
        weather_s3_key = upload_file_to_s3(
            weather_file,
            "open_meteo",
            "rainfall"
        )

        # Store the exact S3 key for the Redshift loading task.
        s3_keys.setdefault("open_meteo", []).append(weather_s3_key)

        logger.info("Weather ingestion completed for %s.", region)

        # Return the results for the downstream Airflow tasks.
    return {
        "s3_keys": s3_keys,
        "weather_json_files": weather_json_files
    }

if __name__ == "__main__":

    # Load environment variables before starting ingestion.
    load_dotenv()

    # Configure logging once for the entire application.
    configure_logging()

    # Start the ingestion process.
    run_ingestion()