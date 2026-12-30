
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUTPUT = ROOT / "data" / "processed"


def main():

    print("=" * 65)
    print("ORDERGUARD | DATE DIMENSION PREPARATION")
    print("=" * 65)

    date_columns = {
    "orders": [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ],
    "order_items": [
        "shipping_limit_date"
    ],
    "order_reviews": [
        "review_creation_date",
        "review_answer_timestamp"
    ]
    }

    all_dates = []

    for dataset, columns in date_columns.items():

        df = pd.read_csv(RAW / f"olist_{dataset}_dataset.csv")

        for column in columns:

            dates = pd.to_datetime(
                df[column],
                errors="coerce"
            ).dropna().dt.normalize()

            all_dates.extend(dates.tolist())

    if not all_dates:
        raise ValueError("No valid dates found in source datasets.")

    min_date = min(all_dates)
    max_date = max(all_dates)

    print("\n1. SOURCE DATE RANGE")
    print("Minimum date:", min_date.date())
    print("Maximum date:", max_date.date())

    calendar = pd.DataFrame({
        "full_date": pd.date_range(
            start=min_date,
            end=max_date,
            freq="D"
        )
    })

    print("\n2. DATE DIMENSION CREATION")

    calendar["date_key"] = (
        calendar["full_date"].dt.strftime("%Y%m%d").astype(int)
    )

    calendar["year"] = calendar["full_date"].dt.year

    calendar["quarter"] = (
        "Q" + calendar["full_date"].dt.quarter.astype(str)
    )

    calendar["month"] = calendar["full_date"].dt.month

    calendar["month_name"] = (
        calendar["full_date"].dt.month_name()
    )

    calendar["day"] = calendar["full_date"].dt.day

    calendar["weekday"] = (
        calendar["full_date"].dt.day_name()
    )

    calendar = calendar[
        [
            "date_key",
            "full_date",
            "year",
            "quarter",
            "month",
            "month_name",
            "day",
            "weekday"
        ]
    ]

    print("\n3. DATA QUALITY VALIDATION")

    print("Calendar records:", len(calendar))
    print("Missing values:", calendar.isna().sum().sum())
    print("Duplicate date keys:", calendar["date_key"].duplicated().sum())
    print("Duplicate dates:", calendar["full_date"].duplicated().sum())

    if calendar["date_key"].isna().any():
        raise ValueError("Missing date keys detected.")

    if calendar["date_key"].duplicated().any():
        raise ValueError("Duplicate date keys detected.")

    print("\n4. OUTPUT")

    OUTPUT.mkdir(parents=True, exist_ok=True)

    output_file = OUTPUT / "dim_date_prepared.csv"

    calendar.to_csv(
        output_file,
        index=False
    )

    print("Saved:", output_file)
    print("Final records:", len(calendar))

    print("\nORDERGUARD DATE DIMENSION PREPARATION COMPLETED.")


if __name__ == "__main__":
    main()
