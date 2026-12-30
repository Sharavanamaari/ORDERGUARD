
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUTPUT = ROOT / "data" / "processed"


def main():

    print("=" * 65)
    print("ORDERGUARD | PAYMENTS DATA PREPARATION")
    print("=" * 65)

    # 1. Load source data
    df = pd.read_csv(RAW / "olist_order_payments_dataset.csv")

    print(f"\nOriginal records: {len(df):,}")

    # 2. Validate composite key
    print("\n1. COMPOSITE KEY VALIDATION")

    key_columns = ["order_id", "payment_sequential"]

    missing_keys = df[key_columns].isna().any(axis=1).sum()
    duplicate_keys = df.duplicated(subset=key_columns).sum()

    print(f"Missing key records: {missing_keys}")
    print(f"Duplicate key records: {duplicate_keys}")

    if missing_keys > 0 or duplicate_keys > 0:
        raise ValueError("Payment composite key validation failed.")

    # 3. Validate numeric columns
    print("\n2. NUMERIC VALIDATION")

    numeric_columns = [
        "payment_sequential",
        "payment_installments",
        "payment_value"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

        print(f"{column} missing values: {df[column].isna().sum()}")

        if df[column].isna().any():
            raise ValueError(f"Invalid values in {column}")

    if (df["payment_value"] < 0).any():
        raise ValueError("Negative payment values detected.")

    # 4. Payment method analysis
    print("\n3. PAYMENT METHOD DISTRIBUTION")

    print(
        df["payment_type"]
        .value_counts(dropna=False)
        .to_string()
    )

    # 5. Financial analysis
    print("\n4. PAYMENT FINANCIAL ANALYSIS")

    total_payment = df["payment_value"].sum()

    print(f"Total payment records: {len(df):,}")
    print(f"Total payment value: {total_payment:,.2f}")
    print(f"Average payment value: {df['payment_value'].mean():,.2f}")

    # 6. Foreign key validation
    print("\n5. FOREIGN KEY VALIDATION")

    orders = pd.read_csv(
        RAW / "olist_orders_dataset.csv",
        usecols=["order_id"]
    )

    unmatched_orders = (~df["order_id"].isin(orders["order_id"])).sum()

    print(f"Unmatched order IDs: {unmatched_orders}")

    if unmatched_orders > 0:
        raise ValueError("Payment foreign key validation failed.")

    # 7. Save prepared data
    OUTPUT.mkdir(parents=True, exist_ok=True)

    output_path = OUTPUT / "fact_payments_prepared.csv"

    df.to_csv(output_path, index=False)

    print("\n6. OUTPUT")
    print(f"Saved: {output_path}")
    print(f"Final records saved: {len(df):,}")

    print("\nPayments preparation completed.")


if __name__ == "__main__":
    main()
