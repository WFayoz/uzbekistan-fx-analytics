
import json
import time
from datetime import date, timedelta
from pathlib import Path

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


BASE_URL = "https://cbu.uz/uz/arkhiv-kursov-valyut/json/"
BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "raw"
RAW_PATH = RAW_DIR / "historical_rates.json"
CHECKPOINT_PATH = RAW_DIR / "checkpoint.jsonl"

CURRENCIES = {"USD", "EUR", "RUB"}
START_DATE = date(2024, 1, 1)
END_DATE = date.today()


def create_session():
    session = requests.Session()

    retry = Retry(
        total=3,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods={"GET"},
        respect_retry_after_header=True
    )

    session.mount(
        "https://",
        HTTPAdapter(max_retries=retry)
    )

    return session


def fetch_rates(session, requested_date):
    url = f"{BASE_URL}all/{requested_date}/"

    response = session.get(url, timeout=30)
    response.raise_for_status()

    return response.json()


def filter_rates(data):
    return [
        item for item in data
        if item["Ccy"] in CURRENCIES
    ]


def load_checkpoint():
    completed = {}

    if CHECKPOINT_PATH.exists():
        with CHECKPOINT_PATH.open(
            "r", encoding="utf-8"
        ) as file:
            for line in file:
                if line.strip():
                    entry = json.loads(line)

                    completed[entry["requested_date"]] = (
                        entry["records"]
                    )

    return completed


def save_checkpoint(requested_date, records):
    entry = {
        "requested_date": requested_date,
        "records": records
    }

    with CHECKPOINT_PATH.open(
        "a", encoding="utf-8"
    ) as file:
        file.write(
            json.dumps(entry, ensure_ascii=False) + "\n"
        )


def fetch_historical_rates(start_date, end_date):
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    completed = load_checkpoint()
    current_date = start_date

    with create_session() as session:

        while current_date <= end_date:
            date_str = current_date.isoformat()

            if date_str not in completed:
                data = fetch_rates(session, date_str)
                filtered_data = filter_rates(data)

                received = {
                    item["Ccy"]
                    for item in filtered_data
                }

                if received != CURRENCIES:
                    raise ValueError(
                        f"Incomplete data for {date_str}"
                    )

                records = [
                    {
                        **item,
                        "requested_date": date_str
                    }
                    for item in filtered_data
                ]

                save_checkpoint(date_str, records)

                completed[date_str] = records

                print(
                    f"Fetched: {date_str} | "
                    f"Records: {len(records)}"
                )

                time.sleep(1)

            current_date += timedelta(days=1)

    return [
        item
        for day, records in sorted(completed.items())
        if start_date.isoformat() <= day <= end_date.isoformat()
        for item in records
    ]


def save_json(data, filepath=RAW_PATH):
    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)

    temp_path = filepath.with_suffix(".tmp")

    with temp_path.open("w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            ensure_ascii=False,
            indent=4
        )

    temp_path.replace(filepath)


def check_data(data):
    unique_keys = {
        (item["Ccy"], item["Date"])
        for item in data
    }

    print("\n--- EXTRACTION REPORT ---")
    print(f"Start date: {START_DATE}")
    print(f"End date: {END_DATE}")
    print(f"Total records: {len(data)}")
    print(f"Unique records: {len(unique_keys)}")
    print(f"Duplicates: {len(data) - len(unique_keys)}")
    print(f"Output: {RAW_PATH}")


if __name__ == "__main__":

    data = fetch_historical_rates(
        START_DATE,
        END_DATE
    )

    save_json(data)
    check_data(data)

    print("\nExtraction completed successfully!")
