
import csv
import os
from datetime import date
from decimal import Decimal
from pathlib import Path

import psycopg
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = BASE_DIR / "data/processed/cleaned_rates.csv"

load_dotenv(BASE_DIR / ".env")


def get_connection():
    return psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )


def read_csv():
    records = []

    with CSV_PATH.open(
        "r", encoding="utf-8", newline=""
    ) as file:
        reader = csv.DictReader(file)

        for row in reader:
            records.append((
                row["currency"],
                date.fromisoformat(row["rate_date"]),
                int(row["nominal"]),
                Decimal(row["official_rate_uzs"]),
                Decimal(row["official_diff_uzs"]),
                Decimal(row["rate_uzs"]),
                Decimal(row["reported_change_uzs"])
            ))

    return records


def load_data(records):
    query = """
        INSERT INTO analytics.exchange_rates (
            currency,
            rate_date,
            nominal,
            official_rate_uzs,
            official_diff_uzs,
            rate_uzs,
            reported_change_uzs
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s)

        ON CONFLICT (currency, rate_date)
        DO UPDATE SET
            nominal = EXCLUDED.nominal,
            official_rate_uzs = EXCLUDED.official_rate_uzs,
            official_diff_uzs = EXCLUDED.official_diff_uzs,
            rate_uzs = EXCLUDED.rate_uzs,
            reported_change_uzs = EXCLUDED.reported_change_uzs;
    """

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.executemany(query, records)

    print(f"Processed {len(records)} records.")


def verify_data():
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT
                    currency,
                    COUNT(*),
                    MIN(rate_date),
                    MAX(rate_date)
                FROM analytics.exchange_rates
                GROUP BY currency
                ORDER BY currency;
            """)

            results = cursor.fetchall()

            print("\n--- DATABASE REPORT ---")

            total = 0

            for currency, count, min_date, max_date in results:
                total += count

                print(
                    f"{currency}: {count} records | "
                    f"{min_date} - {max_date}"
                )

            print(f"Total records in database: {total}")


if __name__ == "__main__":
    data = read_csv()

    if not data:
        raise ValueError("CSV file is empty")

    load_data(data)
    verify_data()

    print("\nData loading completed successfully!")
