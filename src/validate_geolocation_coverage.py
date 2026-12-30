
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUTPUT = ROOT / "data" / "processed"


def validate_coverage(name, source, lookup):

    merged = source.merge(
        lookup[
            [
                "geolocation_zip_code_prefix",
                "geolocation_state",
                "latitude",
                "longitude",
                "geolocation_quality_status"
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

    matched = merged["_merge"] == "both"
    unmatched = ~matched

    print(f"\n{name.upper()} COVERAGE")
    print("Total records:", len(merged))
    print("Matched records:", matched.sum())
    print("Unmatched records:", unmatched.sum())

    coverage = matched.mean() * 100 if len(merged) else 0

    print("Match percentage:", round(coverage, 2), "%")

    print(
        "Matched records with flagged source coordinates:",
        (
            merged.loc[matched, "geolocation_quality_status"]
            == "Contains flagged source coordinates"
        ).sum()
    )

    return merged


def main():

    print("=" * 65)
    print("ORDERGUARD | GEOLOCATION COVERAGE VALIDATION")
    print("=" * 65)

    # Load prepared geographic dimension
    lookup = pd.read_csv(
        OUTPUT / "dim_geolocation_prepared.csv"
    )

    # Load customer and seller data
    customers = pd.read_csv(
        RAW / "olist_customers_dataset.csv"
    )

    sellers = pd.read_csv(
        RAW / "olist_sellers_dataset.csv"
    )

    # Standardize column names for comparison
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

    # Validate customer coverage
    print("\n1. CUSTOMER GEOLOCATION COVERAGE")

    customer_result = validate_coverage(
        "Customer",
        customers,
        lookup
    )

    # Validate seller coverage
    print("\n2. SELLER GEOLOCATION COVERAGE")

    seller_result = validate_coverage(
        "Seller",
        sellers,
        lookup
    )

    # Save detailed coverage results
    OUTPUT.mkdir(parents=True, exist_ok=True)

    customer_result.to_csv(
        OUTPUT / "customer_geolocation_coverage.csv",
        index=False
    )

    seller_result.to_csv(
        OUTPUT / "seller_geolocation_coverage.csv",
        index=False
    )

    print("\n3. OUTPUT")
    print("Saved customer_geolocation_coverage.csv")
    print("Saved seller_geolocation_coverage.csv")

    print("\nGeolocation coverage validation completed.")


if __name__ == "__main__":
    main()
