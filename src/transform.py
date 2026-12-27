import json
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_PATH = BASE_DIR / "data/raw/historical_rates.json"
PROCESSED_DIR = BASE_DIR / "data/processed"
OUTPUT_PATH = PROCESSED_DIR / "cleaned_rates.csv"


def load_data():
    with RAW_PATH.open("r", encoding="utf-8") as file:
        data = json.load(file)

    df = pd.DataFrame(data)

    print(f"Loaded records: {len(df)}")

    return df


def clean_data(df):
    required_columns = [
        "Ccy", "Date", "Nominal", "Rate", "Diff"
    ]

    missing = set(required_columns) - set(df.columns)

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    df = df[required_columns].copy()

    df = df.rename(columns={
        "Ccy": "currency",
        "Date": "rate_date",
        "Nominal": "nominal",
        "Rate": "official_rate_uzs",
        "Diff": "official_diff_uzs"
    })

    df["currency"] = (
        df["currency"].str.strip().str.upper()
    )

    df["rate_date"] = pd.to_datetime(
        df["rate_date"],
        format="%d.%m.%Y",
        errors="coerce"
    )

    numeric_columns = [
        "nominal",
        "official_rate_uzs",
        "official_diff_uzs"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    invalid = df[
        df.isna().any(axis=1)
        | ~df["currency"].isin(["USD", "EUR", "RUB"])
        | (df["nominal"] <= 0)
        | (df["official_rate_uzs"] <= 0)
        ]

    if not invalid.empty:
        PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

        invalid.to_csv(
            PROCESSED_DIR / "invalid_records.csv",
            index=False
        )

        raise ValueError(
            f"Found {len(invalid)} invalid records"
        )

    before = len(df)

    df = df.drop_duplicates()

    if df.duplicated(
            subset=["currency", "rate_date"]
    ).any():
        raise ValueError(
            "Conflicting rates for the same date"
        )

    print(f"Duplicates removed: {before - len(df)}")

    df["rate_uzs"] = (
            df["official_rate_uzs"] / df["nominal"]
    )

    df["reported_change_uzs"] = (
            df["official_diff_uzs"] / df["nominal"]
    )

    df["nominal"] = df["nominal"].astype(int)

    df = df.sort_values(
        by=["currency", "rate_date"]
    ).reset_index(drop=True)

    return df


def save_data(df):
    PROCESSED_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(
        OUTPUT_PATH,
        index=False,
        date_format="%Y-%m-%d"
    )

    print(f"Saved: {OUTPUT_PATH}")


def show_report(df):
    print("\n--- DATA QUALITY REPORT ---")

    print(f"Cleaned records: {len(df)}")
    print(f"Missing values: {df.isna().sum().sum()}")

    print("\nRecords by currency:")
    print(df["currency"].value_counts())

    print("\nDate range:")
    print(df["rate_date"].min())
    print(df["rate_date"].max())

    print("\nFirst 5 records:")
    print(df.head())

    print("\nData types:")
    print(df.dtypes)


if __name__ == "__main__":
    raw_data = load_data()

    cleaned_data = clean_data(raw_data)

    save_data(cleaned_data)
    show_report(cleaned_data)

    print("\nTransformation completed successfully!")
