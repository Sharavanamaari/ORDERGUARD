
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW = PROJECT_ROOT / "data" / "raw"


def investigate():

    # 1. Review missing values by column
    print("\n========== REVIEW DATA ==========")

    reviews = pd.read_csv(RAW / "olist_order_reviews_dataset.csv")

    print("\nMissing values by column:")
    print(reviews.isna().sum())

    # 2. Order status investigation
    print("\n========== ORDER STATUS ==========")

    orders = pd.read_csv(RAW / "olist_orders_dataset.csv")

    print("\nOrder status counts:")
    print(orders["order_status"].value_counts(dropna=False))

    print("\nMissing values in orders:")
    print(orders.isna().sum())

    print("\nMissing order timestamps by status:")
    timestamp_columns = [
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ]

    print(
        orders.groupby("order_status")[timestamp_columns]
        .apply(lambda group: group.isna().sum())
    )

    # 3. Product missing values
    print("\n========== PRODUCT DATA ==========")

    products = pd.read_csv(RAW / "olist_products_dataset.csv")

    print("\nMissing values by product column:")
    print(products.isna().sum())

    # 4. Geolocation duplicate investigation
    print("\n========== GEOLOCATION DATA ==========")

    geo = pd.read_csv(RAW / "olist_geolocation_dataset.csv")

    print("\nTotal geolocation rows:", len(geo))

    print(
        "Exact duplicate rows:",
        geo.duplicated().sum()
    )

    print(
        "Duplicate zip code prefixes:",
        geo.duplicated(
            subset=["geolocation_zip_code_prefix"]
        ).sum()
    )

    print(
        "Unique zip code prefixes:",
        geo["geolocation_zip_code_prefix"].nunique()
    )

    print("\nInvestigation completed.")


if __name__ == "__main__":
    investigate()
