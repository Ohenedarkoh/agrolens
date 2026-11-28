import logging
from pathlib import Path


# Use the logger configured by the main ingestion script.
logger = logging.getLogger(__name__)


# Name of the original SRID file.
SRID_FILE = "Commodity prices _04.11.25.csv"


def get_srid_file():
    """Find and check the original SRID CSV file."""

    # The source CSV is stored in the project's data folder.
    file_path = Path("data") / SRID_FILE

    logger.info("Checking SRID file: %s", file_path)

    # Check that the file exists.
    if not file_path.exists():
        raise FileNotFoundError(f"SRID file was not found: {file_path}")

    # Make sure the path points to a file, not a folder.
    if not file_path.is_file():
        raise ValueError(f"SRID path is not a file: {file_path}")

    # Do not attempt to ingest an empty file.
    if file_path.stat().st_size == 0:
        raise ValueError(f"SRID file is empty: {file_path}")

    logger.info("SRID file passed the basic checks.")

    # Return the file path so the S3 uploader can use it.
    return file_path