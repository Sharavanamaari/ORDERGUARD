
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
PROCESSED = ROOT / "data" / "processed"


DATASETS = {
    "fact_orders": {
        "file": "fact_orders_prepared.csv",
        "key": ["order_id"],
    },
    "fact_order_items": {
        "file": "fact_order_items_prepared.csv",
        "key": ["order_id", "order_item_id"],
    },
    "fact_payments": {
        "file": "fact_payments_prepared.csv",
        "key": ["order_id", "payment_sequential"],
    },
    "fact_reviews": {
        "file": "fact_reviews_prepared.csv",
        "key": None,
    },
    "dim_customers": {
        "file": "dim_customers_prepared.csv",
        "key": ["customer_id"],
    },
    "dim_products": {
        "file": "dim_products_prepared.csv",
        "key": ["product_id"],
    },
    "dim_sellers": {
        "file": "dim_sellers_prepared.csv",
        "key": ["seller_id"],
    },
    "dim_geolocation": {
        "file": "dim_geolocation_prepared.csv",
        "key": [
            "geolocation_zip_code_prefix",
            "geolocation_state",
        ],
    },
    "dim_date": {
        "file": "dim_date_prepared.csv",
        "key": ["date_key"],
    },
}


def main():

    print("=" * 70)
    print("ORDERGUARD | CONSOLIDATED WAREHOUSE VALIDATION")
    print("=" * 70)

    data = {}
    validation_results = []

    # -------------------------------------------------
    # 1. FILE AVAILABILITY AND DATASET INVENTORY
    # -------------------------------------------------

    print("\n1. DATASET INVENTORY")

    for name, config in DATASETS.items():

        filepath = PROCESSED / config["file"]

        if not filepath.exists():
            print(f"MISSING FILE: {config['file']}")
            raise FileNotFoundError(filepath)

        df = pd.read_csv(filepath)

        data[name] = df

        print(
            f"{name:22} | "
            f"Rows: {len(df):>9,} | "
            f"Columns: {len(df.columns):>3}"
        )

    # -------------------------------------------------
    # 2. PRIMARY KEY VALIDATION
    # -------------------------------------------------

    print("\n2. PRIMARY KEY VALIDATION")

    for name, config in DATASETS.items():

        df = data[name]
        keys = config["key"]

        if keys is None:
            print(
                f"{name:22} | "
                "Source review_id is non-unique; "
                "no unique source key asserted."
            )
            continue

        missing = df[keys].isna().any(axis=1).sum()

        duplicates = df.duplicated(
            subset=keys
        ).sum()

        status = (
            "PASS"
            if missing == 0 and duplicates == 0
            else "FAIL"
        )

        print(
            f"{name:22} | "
            f"Missing keys: {missing:>5} | "
            f"Duplicate keys: {duplicates:>5} | "
            f"{status}"
        )

        validation_results.append({
            "dataset": name,
            "check": "Primary key",
            "missing": missing,
            "duplicates": duplicates,
            "status": status,
        })

    # -------------------------------------------------
    # 3. EXACT DUPLICATE ROW VALIDATION
    # -------------------------------------------------

    print("\n3. EXACT DUPLICATE ROW VALIDATION")

    for name, df in data.items():

        duplicates = df.duplicated().sum()

        status = "PASS" if duplicates == 0 else "REVIEW"

        print(
            f"{name:22} | "
            f"Duplicate rows: {duplicates:>6,} | "
            f"{status}"
        )

    # -------------------------------------------------
    # 4. REFERENTIAL INTEGRITY
    # -------------------------------------------------

    print("\n4. REFERENTIAL INTEGRITY")

    relationships = [
        ("fact_orders", "customer_id",
         "dim_customers", "customer_id"),

        ("fact_order_items", "order_id",
         "fact_orders", "order_id"),

        ("fact_order_items", "product_id",
         "dim_products", "product_id"),

        ("fact_order_items", "seller_id",
         "dim_sellers", "seller_id"),

        ("fact_payments", "order_id",
         "fact_orders", "order_id"),

        ("fact_reviews", "order_id",
         "fact_orders", "order_id"),
    ]

    for child, child_col, parent, parent_col in relationships:

        child_values = set(
            data[child][child_col].dropna()
        )

        parent_values = set(
            data[parent][parent_col].dropna()
        )

        unmatched = child_values - parent_values

        status = "PASS" if len(unmatched) == 0 else "FAIL"

        print(
            f"{child:20} -> {parent:18} | "
            f"Unmatched keys: {len(unmatched):>5} | "
            f"{status}"
        )

        validation_results.append({
            "dataset": child,
            "check": f"Relationship to {parent}",
            "missing": 0,
            "duplicates": len(unmatched),
            "status": status,
        })

    # -------------------------------------------------
    # 5. NULL VALUE INVENTORY
    # -------------------------------------------------

    print("\n5. MISSING VALUE INVENTORY")

    for name, df in data.items():

        missing = df.isna().sum().sum()

        print(
            f"{name:22} | "
            f"Missing cells: {missing:>8,}"
        )

    # -------------------------------------------------
    # 6. VALIDATION SUMMARY
    # -------------------------------------------------

    print("\n6. VALIDATION SUMMARY")

    results = pd.DataFrame(validation_results)

    passed = (results["status"] == "PASS").sum()
    failed = (results["status"] == "FAIL").sum()
    review = (results["status"] == "REVIEW").sum()

    print("Checks passed:", passed)
    print("Checks failed:", failed)
    print("Checks requiring review:", review)

    results.to_csv(
        PROCESSED / "warehouse_validation_report.csv",
        index=False
    )

    print("\nSaved: warehouse_validation_report.csv")

    print("\nWAREHOUSE VALIDATION COMPLETED.")


if __name__ == "__main__":
    main()
