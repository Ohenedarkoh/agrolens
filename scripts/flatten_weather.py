import json
import pandas as pd
from pathlib import Path


def flatten_weather(json_files, output_file):
    """
    Combine weather JSON files from one ingestion run
    into a single CSV file for loading into Redshift.
    """

    # Collect daily weather records from all regions.
    weather_records = []

    # Process only files supplied by the current ingestion run.
    # This prevents older weather records from being loaded again.
    for file_path in json_files:
        with open(file_path, "r", encoding="utf-8") as file:
            weather_data = json.load(file)

        # Get the region name from the parent folder.
        region = Path(file_path).parent.name

        # Open-Meteo stores daily observations in parallel lists.
        daily_data = weather_data["daily"]

        # Combine values at each position into one daily record.
        for index, date in enumerate(daily_data["time"]):
            weather_records.append({
                "region": region,
                "date": date,
                "temperature_2m_mean": daily_data["temperature_2m_mean"][index],
                "temperature_2m_max": daily_data["temperature_2m_max"][index],
                "temperature_2m_min": daily_data["temperature_2m_min"][index],
                "precipitation_sum": daily_data["precipitation_sum"][index],
                "wind_speed_10m_max": daily_data["wind_speed_10m_max"][index],
                "weather_code": daily_data["weather_code"][index]
            })

    # Convert the records into a DataFrame.
    weather_df = pd.DataFrame(weather_records)

    # Create the output directory if it does not exist.
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Save the combined weather data as a CSV file.
    weather_df.to_csv(output_path, index=False)

    print(f"Saved {len(weather_df)} weather records to {output_path}")

    # Return the path so the Airflow DAG can use the generated CSV.
    return str(output_path)