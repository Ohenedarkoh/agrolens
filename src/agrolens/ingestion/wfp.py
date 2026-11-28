import logging
from pathlib import Path


logger = logging.getLogger(__name__)


# Name of the original WFP historical prices file.
WFP_FILE = "wfp_food_prices_gha.csv"


def get_wfp_file():
    """Find and check the original WFP CSV file."""

    file_path = Path("data") / WFP_FILE

    logger.info("Checking WFP file: %s", file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"WFP file was not found: {file_path}")

    if not file_path.is_file():
        raise ValueError(f"WFP path is not a file: {file_path}")

    if file_path.stat().st_size == 0:
        raise ValueError(f"WFP file is empty: {file_path}")

    logger.info("WFP file passed the basic checks.")

    return file_path