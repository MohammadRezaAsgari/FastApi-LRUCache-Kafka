"""Ingest data.csv through the FastAPI upsert endpoint."""

import argparse
import csv
import os
from pathlib import Path

import httpx

DEFAULT_API_URL = "http://localhost:8000/api/v1/cities"
DEFAULT_CSV_PATH = Path(__file__).resolve().parent.parent / "data.csv"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--api-url",
        default=os.getenv("API_URL", DEFAULT_API_URL),
        help="FastAPI cities endpoint",
    )
    parser.add_argument(
        "--csv",
        type=Path,
        default=Path(os.getenv("CSV_PATH", DEFAULT_CSV_PATH)),
        help="CSV file to ingest",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    ingested = 0

    with httpx.Client(timeout=30.0) as client, args.csv.open(
        newline="", encoding="utf-8"
    ) as csv_file:
        for row in csv.DictReader(csv_file):
            city = row["city"].strip()
            country_code = row["countyCode"].strip()
            if not city or not country_code:
                continue

            response = client.post(
                args.api_url,
                json={"city": city, "country_code": country_code},
            )
            response.raise_for_status()
            ingested += 1

            if ingested % 500 == 0:
                print(f"Ingested {ingested} rows...")

    print(f"Done. Ingested {ingested} rows from {args.csv}.")


if __name__ == "__main__":
    main()
