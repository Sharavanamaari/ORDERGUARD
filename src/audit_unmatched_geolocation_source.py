
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUTPUT = ROOT / "data" / "processed"


def audit_source(name, unmatched_file, raw_geo, flagged):

    unmatched = pd.read_csv(unmatched_file)

    # Keep only distinct missing postal-prefix/state combinations.
    missing_keys = unmatched[
        ["zip_code_prefix", "state"]
    ].drop_duplicates()

    # Prepare original geolocation records.
    geo = raw_geo.drop_duplicates().copy()

    # Identify source records previously flagged as suspicious.
    flag_keys = flagged[
        [
            "geolocation_zip_code_prefix",
            "geolocation_state",
            "geolocation_lat",
            "geolocation_lng",
            "geolocation_city"
        ]
    ].drop_duplicates()

    geo = geo.merge(
        flag_keys.assign(is_flagged=True),
        on=[
            "geolocation_zip_code_prefix",
            "geolocation_state",
            "geolocation_lat",
            "geolocation_lng",
            "geolocation_city"
        ],
        how="left",
        validate="one_to_one"
    )

    geo["is_flagged"] = geo["is_flagged"].fillna(False)

    # Aggregate original source records by postal prefix and state.
    source_summary = (
        geo.groupby(
            [
                "geolocation_zip_code_prefix",
                "geolocation_state"
            ]
        )
        .agg(
            source_records=("is_flagged", "size"),
            flagged_records=("is_flagged", "sum")
        )
        .reset_index()
    )

    source_summary["unflagged_records"] = (
        source_summary["source_records"]
        - source_summary["flagged_records"]
    )

    # Match missing combinations against original source.
    result = missing_keys.merge(
        source_summary,
        left_on=["zip_code_prefix", "state"],
        right_on=[
            "geolocation_zip_code_prefix",
            "geolocation_state"
        ],
        how="left",
        validate="one_to_one"
    )

    result["source_records"] = (
        result["source_records"].fillna(0).astype(int)
    )

    result["flagged_records"] = (
        result["flagged_records"].fillna(0).astype(int)
    )

    result["unflagged_records"] = (
        result["unflagged_records"].fillna(0).astype(int)
    )

    def classify(row):

        if row["source_records"] == 0:
            return "Not found in original geolocation data"

        if row["unflagged_records"] == 0:
            return "All source coordinates were flagged"

        return "Unflagged source records exist - investigate preparation"

    result["audit_status"] = result.apply(
        classify,
        axis=1
    )

    print(f"\n{name.upper()} SOURCE AUDIT")
    print("Distinct unmatched combinations:", len(result))

    print("\nAudit classification:")
    print(result["audit_status"].value_counts().to_string())

    print("\nDetailed results:")
    print(
        result[
            [
                "zip_code_prefix",
                "state",
                "source_records",
                "flagged_records",
                "unflagged_records",
                "audit_status"
            ]
        ].to_string(index=False)
    )

    return result


def main():

    print("=" * 65)
    print("ORDERGUARD | ORIGINAL GEOLOCATION SOURCE AUDIT")
    print("=" * 65)

    raw_geo = pd.read_csv(
        RAW / "olist_geolocation_dataset.csv"
    )

    flagged = pd.read_csv(
        OUTPUT / "geolocation_suspicious_records.csv"
    )

    customer_audit = audit_source(
        "Customer",
        OUTPUT / "customer_unmatched_geolocation.csv",
        raw_geo,
        flagged
    )

    seller_audit = audit_source(
        "Seller",
        OUTPUT / "seller_unmatched_geolocation.csv",
        raw_geo,
        flagged
    )

    customer_audit.to_csv(
        OUTPUT / "customer_geolocation_source_audit.csv",
        index=False
    )

    seller_audit.to_csv(
        OUTPUT / "seller_geolocation_source_audit.csv",
        index=False
    )

    print("\nAudit files saved successfully.")


if __name__ == "__main__":
    main()