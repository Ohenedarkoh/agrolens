import logging
import os
from pathlib import Path
from datetime import datetime

import boto3


logger = logging.getLogger(__name__)


def upload_file_to_s3(local_file_path, source, dataset):
    """Upload an original source file to the AgroLens S3 bucket."""

    # Get the bucket name from the environment variables.
    bucket_name = os.getenv("S3_BUCKET")

    if not bucket_name:
        raise ValueError("S3_BUCKET is missing from the environment.")

    # Check that the local file exists.
    if not Path(local_file_path).is_file():
        raise FileNotFoundError(
            f"File does not exist: {local_file_path}"
        )

    # Check that the file is not empty.
    if Path(local_file_path).stat().st_size == 0:
        raise ValueError(
            f"Cannot upload an empty file: {local_file_path}"
        )

    # Generate the ingestion date and a timestamp for the filename.
    # The timestamp helps prevent a new run from overwriting an older file.
    ingestion_date = datetime.now().strftime("%Y-%m-%d")
    timestamp = datetime.now().strftime("%Y%m%dT%H%M%S%f")

    # Get the original filename and extension.
    original_file = Path(local_file_path)
    file_extension = original_file.suffix

    # Create a unique filename for the S3 object.
    new_filename = f"{source}_{dataset}_{timestamp}{file_extension}"

    # Follow the S3 folder structure agreed in ADR 0007.
    s3_key = (
        f"source={source}/"
        f"dataset={dataset}/"
        f"ingested_at={ingestion_date}/"
        f"{new_filename}"
    )

    try:
        # Create an S3 client.
        # Boto3 uses the AWS credentials/profile configured on your machine.
        s3_client = boto3.client("s3")

        # Upload the original file to the specified S3 location.
        s3_client.upload_file(
            str(local_file_path),
            bucket_name,
            s3_key
        )

        logger.info(
            "Successfully uploaded %s to s3://%s/%s",
            local_file_path,
            bucket_name,
            s3_key
        )

        # Return the S3 location for logging by the main script.
        return s3_key

    except Exception:
        logger.exception("Failed to upload %s to S3.", local_file_path)
        raise