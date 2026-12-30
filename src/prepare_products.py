
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUTPUT = ROOT / "data" / "processed"


def main():

    print("=" * 65)
    print("ORDERGUARD | PRODUCT DIMENSION PREPARATION")
    print("=" * 65)

    # 1. Load source data
    df = pd.read_csv(RAW / "olist_products_dataset.csv")

    print(f"\nOriginal records: {len(df):,}")

    # 2. Validate primary key
    print("\n1. PRODUCT KEY VALIDATION")

    print("Missing product IDs:", df["product_id"].isna().sum())
    print("Duplicate product IDs:", df["product_id"].duplicated().sum())

    if df["product_id"].isna().any() or df["product_id"].duplicated().any():
        raise ValueError("Product primary key validation failed.")

    # 3. Missing value analysis
    print("\n2. MISSING VALUE ANALYSIS")

    print(df.isna().sum().to_string())

    # 4. Product category analysis
    print("\n3. PRODUCT CATEGORY ANALYSIS")

    print("Unique categories:", df["product_category_name"].nunique())

    print("\nTop 10 product categories:")

    print(
        df["product_category_name"]
        .value_counts()
        .head(10)
        .to_string()
    )

    # 5. Product physical measurements
    print("\n4. PRODUCT MEASUREMENT VALIDATION")

    measurement_columns = [
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm"
    ]

    for column in measurement_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")
        print(f"{column} missing values: {df[column].isna().sum()}")

    # 6. Foreign key validation
    print("\n5. ORDER ITEM RELATIONSHIP VALIDATION")

    order_items = pd.read_csv(
        RAW / "olist_order_items_dataset.csv",
        usecols=["product_id"]
    )

    unmatched_products = (
        ~order_items["product_id"].isin(df["product_id"])
    ).sum()

    print("Order items with unmatched products:", unmatched_products)

    if unmatched_products > 0:
        raise ValueError("Product foreign key validation failed.")

    # 7. Add translated category names
    translation_path = RAW / "product_category_name_translation.csv"

    translations = pd.read_csv(translation_path)

    df = df.merge(
        translations,
        on="product_category_name",
        how="left",
        validate="many_to_one"
    )

    # 8. Save prepared dimension
    OUTPUT.mkdir(parents=True, exist_ok=True)

    output_path = OUTPUT / "dim_products_prepared.csv"

    df.to_csv(output_path, index=False)

    print("\n6. OUTPUT")
    print(f"Saved: {output_path}")
    print(f"Final records saved: {len(df):,}")

    print("\nProduct dimension preparation completed.")


if __name__ == "__main__":
    main()
