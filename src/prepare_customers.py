
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUTPUT = ROOT / "data" / "processed"


def main():

    print("=" * 65)
    print("ORDERGUARD | CUSTOMER DIMENSION PREPARATION")
    print("=" * 65)

    # 1. Load source data
    df = pd.read_csv(RAW / "olist_customers_dataset.csv")

    print(f"\nOriginal records: {len(df):,}")

    # 2. Validate customer IDs
    print("\n1. CUSTOMER KEY VALIDATION")

    print("Missing customer IDs:", df["customer_id"].isna().sum())
    print("Duplicate customer IDs:", df["customer_id"].duplicated().sum())

    print(
        "Unique customer IDs:",
        df["customer_id"].nunique()
    )

    print(
        "Unique customer persons:",
        df["customer_unique_id"].nunique()
    )

    if df["customer_id"].isna().any() or df["customer_id"].duplicated().any():
        raise ValueError("Customer primary key validation failed.")

    if df["customer_unique_id"].isna().any():
        raise ValueError("Missing customer_unique_id detected.")

    # 3. Missing value analysis
    print("\n2. MISSING VALUE ANALYSIS")

    print(df.isna().sum().to_string())

    # 4. Geographic analysis
    print("\n3. CUSTOMER STATE DISTRIBUTION")

    print(
        df["customer_state"]
        .value_counts()
        .head(10)
        .to_string()
    )

    print("\n4. TOP 10 CUSTOMER CITIES")

    print(
        df["customer_city"]
        .value_counts()
        .head(10)
        .to_string()
    )

    # 5. Customer relationship validation
    print("\n5. ORDER RELATIONSHIP VALIDATION")

    orders = pd.read_csv(
        RAW / "olist_orders_dataset.csv",
        usecols=["customer_id"]
    )

    unmatched_customers = (
        ~orders["customer_id"].isin(df["customer_id"])
    ).sum()

    print("Orders with unmatched customers:", unmatched_customers)

    if unmatched_customers > 0:
        raise ValueError("Customer relationship validation failed.")

    # 6. Save prepared dimension
    OUTPUT.mkdir(parents=True, exist_ok=True)

    output_path = OUTPUT / "dim_customers_prepared.csv"

    df.to_csv(output_path, index=False)

    print("\n6. OUTPUT")
    print(f"Saved: {output_path}")
    print(f"Final records saved: {len(df):,}")

    print("\nCustomer dimension preparation completed.")


if __name__ == "__main__":
    main()
