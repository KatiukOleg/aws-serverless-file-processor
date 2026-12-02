import json
import logging
import os
from urllib.parse import unquote_plus

import boto3

from src.processor import process_csv

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

MAX_FILE_SIZE = 1024 * 1024

def lambda_handler(event, context):
    s3 = boto3.client("s3")
    output_bucket = os.environ["OUTPUT_BUCKET"]

    processed_files = 0

    for record in event["Records"]:
        input_bucket = record["s3"]["bucket"]["name"]

        object_key = unquote_plus(
            record["s3"]["object"]["key"]
        )

        try:
            response = s3.get_object(
                Bucket=input_bucket,
                Key=object_key
            )

            body = response["Body"]

            try:
                if response["ContentLength"] > MAX_FILE_SIZE:
                    raise ValueError("File is too large")

                content = body.read().decode("utf-8-sig")
            finally:
                body.close()

            report = process_csv(content)
            report["source_file"] = object_key

            output_key = f"reports/{object_key}.json"

            s3.put_object(
                Bucket=output_bucket,
                Key=output_key,
                Body=json.dumps(report).encode("utf-8"),
                ContentType="application/json"
            )

            processed_files += 1

            logger.info(
                "Succesfully processed file: %s",
                object_key
            )

        except Exception:
            logger.exception(
                "Failed to process file: %5",
                object_key
            )
            raise

    return {
        "processed_files": processed_files
    }