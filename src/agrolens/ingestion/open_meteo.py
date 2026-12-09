import json
import logging
from pathlib import Path
import time

import requests


logger = logging.getLogger(__name__)


# Open-Meteo historical weather API.
API_URL = "https://archive-api.open-meteo.com/v1/archive"


# Weather variables required for AgroLens.
WEATHER_VARIABLES = [
    "temperature_2m_mean",
    "temperature_2m_max",
    "temperature_2m_min",
    "precipitation_sum",
    "wind_speed_10m_max",
    "weather_code",
]



def fetch_weather(latitude, longitude, start_date, end_date):
    """Fetch historical weather data from Open-Meteo."""

    parameters = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": start_date,
        "end_date": end_date,
        "daily": ",".join(WEATHER_VARIABLES),
        "timezone": "auto"
    }

    # Retry temporary API failures up to three times.
    max_attempts = 3

    for attempt in range(1, max_attempts + 1):
        try:
            logger.info(
                "Requesting weather data for coordinates: %s, %s "
                "(attempt %s of %s)",
                latitude,
                longitude,
                attempt,
                max_attempts
            )

            response = requests.get(
                API_URL,
                params=parameters,
                timeout=120
            )

            response.raise_for_status()

            weather_data = response.json()

            if "daily" not in weather_data:
                raise ValueError(
                    "The API response does not contain daily weather data."
                )

            logger.info("Weather data fetched successfully.")

            return weather_data

        except requests.RequestException:
            logger.exception(
                "Open-Meteo request failed on attempt %s.",
                attempt
            )

            if attempt == max_attempts:
                raise

            logger.info("Retrying in 10 seconds...")
            time.sleep(10)

        except ValueError:
            logger.exception("Could not read the weather API response.")
            raise


def save_raw_weather(weather_data, city, start_date, end_date):
    """Save the original weather API response as a JSON file."""

    # Create a separate folder for each city.
    city_folder = city.lower().replace(" ", "_")

    output_folder = Path("data") / "weather_raw" / city_folder

    # Use the city and date range to name the JSON file.
    file_path = output_folder / f"{start_date}_{end_date}.json"

    try:
        # Create the folder if it does not already exist.
        output_folder.mkdir(parents=True, exist_ok=True)

        # Save the API response as JSON without transforming the data.
        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(weather_data, file, indent=4)

        logger.info("Raw weather data saved to %s", file_path)

        return file_path

    except (OSError, TypeError, ValueError):
        logger.exception("Could not save weather data for %s.", city)
        raise