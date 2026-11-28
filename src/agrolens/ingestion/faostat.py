import logging
from pathlib import Path


logger = logging.getLogger(__name__)


# Name of the original FAOSTAT production data file.
FAOSTAT_FILE = "FAOSTAT_data_en_11-23-2026 .csv"


def get_faostat_file():
    """Find and check the original FAOSTAT CSV file."""

    file_path = Path("data") / FAOSTAT_FILE

    logger.info("Checking FAOSTAT file: %s", file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"FAOSTAT file was not found: {file_path}"
        )

    if not file_path.is_file():
        raise ValueError(
            f"FAOSTAT path is not a file: {file_path}"
        )

    if file_path.stat().st_size == 0:
        raise ValueError(
            f"FAOSTAT file is empty: {file_path}"
        )

    logger.info("FAOSTAT file passed the basic checks.")

    return file_path