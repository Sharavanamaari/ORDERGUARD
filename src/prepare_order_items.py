
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUTPUT = ROOT / "data" / "processed"


def main():

    print("=" * 65)
    print("ORDERGUARD | ORDER ITEMS DATA PREPARATION")
    print("=" * 65)

    # 1. Load source data
    df = pd.read_csv(RAW / "olist_order_items_dataset.csv")

    print(f"\nOriginal records: {len(df):,}")

    # 2. Validate composite primary key
    print("\n1. COMPOSITE KEY VALIDATION")

    key_columns = ["order_id", "order_item_id"]

    missing_keys = df[key_columns].isna().any(axis=1).sum()
    duplicate_keys = df.duplicated(subset=key_columns).sum()

    print(f"Missing key records: {missing_keys}")
    print(f"Duplicate key records: {duplicate_keys}")

    if missing_keys > 0 or duplicate_keys > 0:
        raise ValueError("Composite key validation failed.")

    # 3. Validate numeric columns
    print("\n2. NUMERIC VALIDATION")

    numeric_columns = ["price", "freight_value"]

    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

        print(f"{column} missing values: {df[column].isna().sum()}")

        if df[column].isna().any():
            raise ValueError(f"Invalid numeric values in {column}")

    # 4. Convert shipping date
    df["shipping_limit_date"] = pd.to_datetime(
        df["shipping_limit_date"],
        errors="coerce"
    )

    print(
        "Missing shipping dates:",
        df["shipping_limit_date"].isna().sum()
    )

    # 5. Calculate financial metrics
    print("\n3. FINANCIAL ANALYSIS")

    total_price = df["price"].sum()
    total_freight = df["freight_value"].sum()
    total_items = len(df)

    df["item_total_value"] = (
        df["price"] + df["freight_value"]
    )

    total_item_value = df["item_total_value"].sum()

    print(f"Total order items: {total_items:,}")
    print(f"Product sales value: {total_price:,.2f}")
    print(f"Freight value: {total_freight:,.2f}")
    print(f"Combined item value: {total_item_value:,.2f}")

    # 6. Validate foreign keys
    print("\n4. FOREIGN KEY VALIDATION")

    orders = pd.read_csv(
        RAW / "olist_orders_dataset.csv",
        usecols=["order_id"]
    )

    products = pd.read_csv(
        RAW / "olist_products_dataset.csv",
        usecols=["product_id"]
    )

    sellers = pd.read_csv(
        RAW / "olist_sellers_dataset.csv",
        usecols=["seller_id"]
    )

    unmatched_orders = (~df["order_id"].isin(orders["order_id"])).sum()
    unmatched_products = (~df["product_id"].isin(products["product_id"])).sum()
    unmatched_sellers = (~df["seller_id"].isin(sellers["seller_id"])).sum()

    print(f"Unmatched order IDs: {unmatched_orders}")
    print(f"Unmatched product IDs: {unmatched_products}")
    print(f"Unmatched seller IDs: {unmatched_sellers}")

    if unmatched_orders + unmatched_products + unmatched_sellers > 0:
        raise ValueError("Foreign key validation failed.")

    # 7. Save prepared data
    OUTPUT.mkdir(parents=True, exist_ok=True)

    output_path = OUTPUT / "fact_order_items_prepared.csv"

    df.to_csv(output_path, index=False)

    print("\n5. OUTPUT")
    print(f"Saved: {output_path}")
    print(f"Final records saved: {len(df):,}")

    print("\nOrder items preparation completed.")


if __name__ == "__main__":
    main()
