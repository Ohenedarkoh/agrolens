import logging
import os
import time
from pathlib import Path

from dotenv import load_dotenv

# Import the source-specific ingestion functions.
from src.agrolens.ingestion.srid import get_srid_file
from src.agrolens.ingestion.wfp import get_wfp_file
from src.agrolens.ingestion.faostat import get_faostat_file
from src.agrolens.ingestion.open_meteo import (
    fetch_weather,
    save_raw_weather
)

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

    # 1. SRID MARKET PRICES


    logger.info("Starting SRID ingestion.")

    srid_file = get_srid_file()

    upload_file_to_s3(
        srid_file,
        "srid",
        "market_prices"
    )

    logger.info("SRID ingestion completed.")

    
    # 2. WFP HISTORICAL MARKET PRICES
  

    logger.info("Starting WFP ingestion.")

    wfp_file = get_wfp_file()

    upload_file_to_s3(
        wfp_file,
        "wfp",
        "historical_prices"
    )

    logger.info("WFP ingestion completed.")

    
    # 3. FAOSTAT PRODUCTION DATA
   

    logger.info("Starting FAOSTAT ingestion.")

    faostat_file = get_faostat_file()

    upload_file_to_s3(
        faostat_file,
        "faostat",
        "production"
    )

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
    for index, location in enumerate(weather_locations):

        region = location["region"]
        latitude = location["latitude"]
        longitude = location["longitude"]

        logger.info("Processing weather data for %s.", region)

        # Fetch the weather data from Open-Meteo.
        weather_data = fetch_weather(
            latitude,
            longitude,
            start_date,
            end_date
        )

        # Save the original API response locally as JSON.
        weather_file = save_raw_weather(
            weather_data,
            region,
            start_date,
            end_date
        )

        # Upload the JSON file to the rainfall S3 prefix.
        upload_file_to_s3(
            weather_file,
            "open_meteo",
            "rainfall"
        )

        logger.info("Weather ingestion completed for %s.", region)
                # Pause between requests to reduce the risk of API rate limits.
        if index < len(weather_locations) - 1:
            logger.info("Waiting 60 seconds before the next weather request.")
            time.sleep(60)

    logger.info("All AgroLens ingestion tasks completed successfully.")


if __name__ == "__main__":

    # Load environment variables before starting ingestion.
    load_dotenv()

    # Configure logging once for the entire application.
    configure_logging()

    # Start the ingestion process.
    run_ingestion()