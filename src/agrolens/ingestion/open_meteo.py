import json
import logging
from pathlib import Path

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

    # These parameters tell the API which location, dates and
    # weather measurements we want.
    parameters = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": start_date,
        "end_date": end_date,
        "daily": ",".join(WEATHER_VARIABLES),
        "timezone": "auto"
    }

    try:
        logger.info(
            "Requesting weather data for coordinates: %s, %s",
            latitude,
            longitude
        )

        # Send the request to Open-Meteo.
        # The timeout prevents the script from waiting indefinitely.
        response = requests.get(
            API_URL,
            params=parameters,
            timeout=30
        )

        # Raise an error if the API request was unsuccessful.
        response.raise_for_status()

        # Convert the API's JSON response into a Python dictionary.
        weather_data = response.json()

        # Check that the API returned the daily weather information.
        if "daily" not in weather_data:
            raise ValueError(
                "The API response does not contain daily weather data."
            )

        logger.info("Weather data fetched successfully.")

        return weather_data

    except requests.RequestException:
        logger.exception("Could not fetch weather data from Open-Meteo.")
        raise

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