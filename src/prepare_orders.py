
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUTPUT = ROOT / "data" / "processed"


def main():

    print("=" * 65)
    print("ORDERGUARD | ORDERS DATA PREPARATION")
    print("=" * 65)

    df = pd.read_csv(RAW / "olist_orders_dataset.csv")

    print(f"\nOriginal records: {len(df):,}")

    # Primary key validation
    if df["order_id"].isna().any():
        raise ValueError("Missing order IDs detected.")

    if df["order_id"].duplicated().any():
        raise ValueError("Duplicate order IDs detected.")

    # Convert date columns
    date_columns = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ]

    for column in date_columns:
        df[column] = pd.to_datetime(df[column], errors="coerce")

    # Identify eligible delivered orders
    delivered = df["order_status"].eq("delivered")

    df["delivery_eligible"] = (
        delivered
        & df["order_delivered_customer_date"].notna()
        & df["order_estimated_delivery_date"].notna()
    )

    # Classify delivery performance
    df["delivery_status"] = "Not Applicable"

    missing_timestamps = (
        delivered & ~df["delivery_eligible"]
    )

    df.loc[missing_timestamps, "delivery_status"] = "Missing Timestamp"

    eligible = df["delivery_eligible"]

    late = (
        df["order_delivered_customer_date"]
        > df["order_estimated_delivery_date"]
    )

    df.loc[eligible & late, "delivery_status"] = "Late"
    df.loc[eligible & ~late, "delivery_status"] = "On Time"

    # KPI calculation
    eligible_count = int(eligible.sum())
    late_count = int((df["delivery_status"] == "Late").sum())
    on_time_count = int((df["delivery_status"] == "On Time").sum())

    late_rate = (
        late_count / eligible_count * 100
        if eligible_count else 0
    )

    print("\nDELIVERY PERFORMANCE")
    print(f"Total orders: {len(df):,}")
    print(f"Delivered orders: {delivered.sum():,}")
    print(f"Eligible delivered orders: {eligible_count:,}")
    print(f"Missing timestamp orders: {missing_timestamps.sum():,}")
    print(f"Late orders: {late_count:,}")
    print(f"On-time orders: {on_time_count:,}")
    print(f"Late delivery rate: {late_rate:.2f}%")

    # Save all orders
    OUTPUT.mkdir(parents=True, exist_ok=True)

    output_path = OUTPUT / "fact_orders_prepared.csv"
    df.to_csv(output_path, index=False)

    print(f"\nSaved: {output_path}")
    print(f"Final records saved: {len(df):,}")
    print("\nOrders preparation completed.")


if __name__ == "__main__":
    main()
