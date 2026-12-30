
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUTPUT = ROOT / "data" / "processed"


def investigate(name, source, lookup):

    merged = source.merge(
        lookup[
            [
                "geolocation_zip_code_prefix",
                "geolocation_state"
            ]
        ],
        left_on=["zip_code_prefix", "state"],
        right_on=[
            "geolocation_zip_code_prefix",
            "geolocation_state"
        ],
        how="left",
        validate="many_to_one",
        indicator=True
    )

    unmatched = merged[merged["_merge"] == "left_only"].copy()

    print(f"\n{name.upper()} UNMATCHED RECORDS")
    print("Unmatched records:", len(unmatched))

    print("\nTop missing postal prefixes:")
    print(
        unmatched.groupby(
            ["zip_code_prefix", "state"]
        ).size()
        .sort_values(ascending=False)
        .head(20)
    )

    print("\nUnmatched records by state:")
    print(
        unmatched["state"]
        .value_counts()
        .head(15)
    )

    return unmatched


def main():

    print("=" * 65)
    print("ORDERGUARD | UNMATCHED GEOLOCATION INVESTIGATION")
    print("=" * 65)

    lookup = pd.read_csv(
        OUTPUT / "dim_geolocation_prepared.csv"
    )

    customers = pd.read_csv(
        RAW / "olist_customers_dataset.csv"
    )

    sellers = pd.read_csv(
        RAW / "olist_sellers_dataset.csv"
    )

    customers = customers.rename(
        columns={
            "customer_zip_code_prefix": "zip_code_prefix",
            "customer_state": "state"
        }
    )

    sellers = sellers.rename(
        columns={
            "seller_zip_code_prefix": "zip_code_prefix",
            "seller_state": "state"
        }
    )

    customer_unmatched = investigate(
        "Customer",
        customers,
        lookup
    )

    seller_unmatched = investigate(
        "Seller",
        sellers,
        lookup
    )

    customer_unmatched.to_csv(
        OUTPUT / "customer_unmatched_geolocation.csv",
        index=False
    )

    seller_unmatched.to_csv(
        OUTPUT / "seller_unmatched_geolocation.csv",
        index=False
    )

    print("\nInvestigation files saved successfully.")


if __name__ == "__main__":
    main()
