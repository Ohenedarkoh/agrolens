
import csv
import json
from pathlib import Path

# Locate the project folders.
input_directory = Path("data/weather_raw")
output_file = Path("data/processed/open_meteo_rainfall.csv")

# These are the daily measurements returned by Open-Meteo.
weather_fields = [
    "temperature_2m_mean",
    "temperature_2m_max",
    "temperature_2m_min",
    "precipitation_sum",
    "wind_speed_10m_max",
    "weather_code",
]

# Match the column order of the Redshift raw table.
output_columns = ["region", "date"] + weather_fields

# Find all ten regional JSON files.
json_files = list(input_directory.rglob("*.json"))

if not json_files:
    raise FileNotFoundError(
        f"No JSON files found under {input_directory}"
    )

# Create the output directory if it does not exist.
output_file.parent.mkdir(parents=True, exist_ok=True)

total_rows = 0

with output_file.open("w", newline="", encoding="utf-8") as csv_file:
    writer = csv.DictWriter(csv_file, fieldnames=output_columns)
    writer.writeheader()

    for json_file in json_files:
        # The parent folder identifies the region.
        region = json_file.parent.name.replace("_", " ").upper()

        print(f"Processing: {region}")

        with json_file.open("r", encoding="utf-8") as file:
            weather_data = json.load(file)

        daily_data = weather_data["daily"]

        # Get the date array and all six measurement arrays.
        dates = daily_data["time"]

        # Make sure every measurement has one value per date.
        for field in weather_fields:
            if len(daily_data[field]) != len(dates):
                raise ValueError(
                    f"Unequal array lengths in {json_file}: {field}"
                )

        # Combine corresponding array positions into daily rows.
        for index, date in enumerate(dates):
            row = {
                "region": region,
                "date": date,
            }

            for field in weather_fields:
                row[field] = daily_data[field][index]

            writer.writerow(row)
            total_rows += 1

        print(f"Completed: {region} ({len(dates)} observations)")

print(f"\nTotal rows written: {total_rows}")
print(f"Output file: {output_file}")
