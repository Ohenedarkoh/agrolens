
import csv
import logging
from datetime import datetime
from pathlib import Path


logger = logging.getLogger(__name__)

SRID_FILE = "Commodity prices _04.11.25.csv"


def get_srid_file():
    """Validate and prepare the SRID CSV for Redshift ingestion."""

    source_file = Path("data") / SRID_FILE
    output_file = Path("data/processed/srid_market_prices.csv")

    if not source_file.exists():
        raise FileNotFoundError(f"SRID file was not found: {source_file}")

    if not source_file.is_file() or source_file.stat().st_size == 0:
        raise ValueError(f"SRID file is invalid: {source_file}")

    output_file.parent.mkdir(parents=True, exist_ok=True)

    with source_file.open(
        "r", encoding="utf-8-sig", newline=""
    ) as source:
        reader = csv.DictReader(source)

        if not reader.fieldnames or "date" not in reader.fieldnames:
            raise ValueError("SRID CSV must contain a date column.")

        with output_file.open(
            "w", encoding="utf-8", newline=""
        ) as destination:
            writer = csv.DictWriter(
                destination,
                fieldnames=reader.fieldnames
            )
            writer.writeheader()

            row_count = 0

            for row_number, row in enumerate(reader, start=2):
                date_value = row["date"].strip()

                if date_value:
                    try:
                        parsed_date = datetime.strptime(
                            date_value, "%d-%m-%Y"
                        )
                    except ValueError as error:
                        raise ValueError(
                            f"Invalid SRID date at CSV row {row_number}: "
                            f"{date_value}"
                        ) from error

                    row["date"] = parsed_date.strftime("%Y-%m-%d")

                writer.writerow(row)
                row_count += 1

    logger.info(
        "Prepared SRID CSV: %s (%s rows)",
        output_file,
        row_count
    )

    return output_file
