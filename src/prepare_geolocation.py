
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUTPUT = ROOT / "data" / "processed"


def main():

    print("=" * 65)
    print("ORDERGUARD | GEOLOCATION DIMENSION PREPARATION")
    print("=" * 65)

    # 1. Load source and anomaly investigation results
    df = pd.read_csv(RAW / "olist_geolocation_dataset.csv")

    original_count = len(df)

    df = df.drop_duplicates().copy()

    anomaly_path = OUTPUT / "geolocation_suspicious_records.csv"

    suspicious = pd.read_csv(anomaly_path)

    print("\nOriginal records:", f"{original_count:,}")
    print("After exact deduplication:", f"{len(df):,}")
    print("Previously flagged records:", f"{len(suspicious):,}")

    # 2. Mark suspicious records using their original row attributes
    key_columns = [
        "geolocation_zip_code_prefix",
        "geolocation_lat",
        "geolocation_lng",
        "geolocation_city",
        "geolocation_state"
    ]

    flagged_keys = suspicious[key_columns].drop_duplicates().copy()
    flagged_keys["is_suspicious"] = True

    df = df.merge(
        flagged_keys,
        on=key_columns,
        how="left",
        validate="many_to_one"
    )

    df["is_suspicious"] = (
        df["is_suspicious"].fillna(False).astype(bool)
    )

    print("\n1. ANOMALY FLAG VALIDATION")
    print("Flagged records:", df["is_suspicious"].sum())
    print("Unflagged records:", (~df["is_suspicious"]).sum())

    # 3. Calculate postal-prefix and state-level lookup
    print("\n2. GEOGRAPHIC LOOKUP PREPARATION")

    reliable = df[~df["is_suspicious"]].copy()

    lookup = (
        reliable.groupby(
            [
                "geolocation_zip_code_prefix",
                "geolocation_state"
            ]
        )
        .agg(
            latitude=("geolocation_lat", "median"),
            longitude=("geolocation_lng", "median"),
            valid_coordinate_records=("geolocation_lat", "size"),
            unique_cities=("geolocation_city", "nunique")
        )
        .reset_index()
    )

    # 4. Add anomaly counts
    anomaly_counts = (
        df.groupby(
            [
                "geolocation_zip_code_prefix",
                "geolocation_state"
            ]
        )["is_suspicious"]
        .sum()
        .reset_index(name="flagged_coordinate_records")
    )

    lookup = lookup.merge(
        anomaly_counts,
        on=[
            "geolocation_zip_code_prefix",
            "geolocation_state"
        ],
        how="left",
        validate="one_to_one"
    )

    lookup["geolocation_quality_status"] = (
        lookup["flagged_coordinate_records"]
        .gt(0)
        .map({
            True: "Contains flagged source coordinates",
            False: "No flagged source coordinates"
        })
    )

    # 5. Validate composite key
    print("\n3. LOOKUP KEY VALIDATION")

    duplicate_keys = lookup.duplicated(
        subset=[
            "geolocation_zip_code_prefix",
            "geolocation_state"
        ]
    ).sum()

    print("Lookup records:", len(lookup))
    print("Duplicate composite keys:", duplicate_keys)

    if duplicate_keys > 0:
        raise ValueError("Geolocation composite key validation failed.")

    # 6. Validate output coordinates
    print("\n4. COORDINATE VALIDATION")

    print("Missing latitude:", lookup["latitude"].isna().sum())
    print("Missing longitude:", lookup["longitude"].isna().sum())

    invalid_coordinates = (
        ~lookup["latitude"].between(-90, 90) |
        ~lookup["longitude"].between(-180, 180)
    ).sum()

    print("Invalid output coordinates:", invalid_coordinates)

    if lookup[["latitude", "longitude"]].isna().any().any():
        raise ValueError("Prepared coordinates contain missing values.")

    if invalid_coordinates > 0:
        raise ValueError("Prepared coordinates contain invalid values.")

    # 7. Save dimension
    OUTPUT.mkdir(parents=True, exist_ok=True)

    output_path = OUTPUT / "dim_geolocation_prepared.csv"

    lookup.to_csv(output_path, index=False)

    print("\n5. OUTPUT")
    print("Saved:", output_path)
    print("Final lookup records:", len(lookup))

    print("\nGeolocation dimension preparation completed.")


if __name__ == "__main__":
    main()
