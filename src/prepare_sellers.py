
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUTPUT = ROOT / "data" / "processed"


def main():

    print("=" * 65)
    print("ORDERGUARD | SELLER DIMENSION PREPARATION")
    print("=" * 65)

    # 1. Load seller data
    df = pd.read_csv(RAW / "olist_sellers_dataset.csv")

    print(f"\nOriginal records: {len(df):,}")

    # 2. Primary key validation
    print("\n1. SELLER KEY VALIDATION")

    print("Missing seller IDs:", df["seller_id"].isna().sum())
    print("Duplicate seller IDs:", df["seller_id"].duplicated().sum())

    if df["seller_id"].isna().any() or df["seller_id"].duplicated().any():
        raise ValueError("Seller primary key validation failed.")

    # 3. Missing values
    print("\n2. MISSING VALUE ANALYSIS")
    print(df.isna().sum().to_string())

    # 4. Geographic analysis
    print("\n3. SELLER GEOGRAPHIC ANALYSIS")

    print("\nTop 10 seller states:")
    print(df["seller_state"].value_counts().head(10).to_string())

    print("\nTop 10 seller cities:")
    print(df["seller_city"].value_counts().head(10).to_string())

    print("\nUnique seller states:", df["seller_state"].nunique())
    print("Unique seller cities:", df["seller_city"].nunique())

    # 5. Foreign key validation
    print("\n4. ORDER ITEM RELATIONSHIP VALIDATION")

    order_items = pd.read_csv(
        RAW / "olist_order_items_dataset.csv",
        usecols=["seller_id"]
    )

    unmatched_sellers = (
        ~order_items["seller_id"].isin(df["seller_id"])
    ).sum()

    print("Order items with unmatched sellers:", unmatched_sellers)

    if unmatched_sellers > 0:
        raise ValueError("Seller foreign key validation failed.")

    # 6. Save prepared dimension
    OUTPUT.mkdir(parents=True, exist_ok=True)

    output_path = OUTPUT / "dim_sellers_prepared.csv"
    df.to_csv(output_path, index=False)

    print("\n5. OUTPUT")
    print(f"Saved: {output_path}")
    print(f"Final records saved: {len(df):,}")

    print("\nSeller dimension preparation completed.")


if __name__ == "__main__":
    main()
