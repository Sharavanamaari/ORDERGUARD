
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUTPUT = ROOT / "data" / "processed"


def main():

    print("=" * 65)
    print("ORDERGUARD | GEOLOCATION OUTLIER INVESTIGATION")
    print("=" * 65)

    df = pd.read_csv(RAW / "olist_geolocation_dataset.csv")

    # Remove exact duplicate rows for investigation
    df = df.drop_duplicates().copy()

    # 1. Inspect extreme coordinate ranges
    summary = (
        df.groupby("geolocation_zip_code_prefix")
        .agg(
            record_count=("geolocation_lat", "size"),
            state_count=("geolocation_state", "nunique"),
            state=("geolocation_state", "first"),
            min_lat=("geolocation_lat", "min"),
            max_lat=("geolocation_lat", "max"),
            min_lng=("geolocation_lng", "min"),
            max_lng=("geolocation_lng", "max")
        )
        .reset_index()
    )

    summary["latitude_range"] = summary["max_lat"] - summary["min_lat"]
    summary["longitude_range"] = summary["max_lng"] - summary["min_lng"]

    # 2. Identify extreme prefixes
    outliers = summary[
        (summary["latitude_range"] > 5) |
        (summary["longitude_range"] > 5) |
        (summary["state_count"] > 1)
    ].copy()

    print("\n1. EXTREME POSTAL PREFIXES")

    print("Prefixes flagged for investigation:", len(outliers))

    print(
        outliers.sort_values(
            "latitude_range",
            ascending=False
        ).head(15).to_string(index=False)
    )

    # 3. Inspect individual records
    print("\n2. INDIVIDUAL COORDINATE RECORDS")

    sample_prefixes = (
        outliers.sort_values(
            "latitude_range",
            ascending=False
        )["geolocation_zip_code_prefix"]
        .head(5)
        .tolist()
    )

    details = df[
        df["geolocation_zip_code_prefix"].isin(sample_prefixes)
    ].sort_values("geolocation_zip_code_prefix")

    print(details.to_string(index=False))

    # 4. State consistency
    print("\n3. MULTI-STATE POSTAL PREFIXES")

    multi_state = summary[summary["state_count"] > 1]

    print(multi_state.to_string(index=False))

    # 5. Save investigation outputs
    OUTPUT.mkdir(parents=True, exist_ok=True)

    outliers.to_csv(
        OUTPUT / "geolocation_outlier_prefixes.csv",
        index=False
    )

    details.to_csv(
        OUTPUT / "geolocation_outlier_details.csv",
        index=False
    )

    print("\n4. OUTPUT")
    print("Saved geolocation_outlier_prefixes.csv")
    print("Saved geolocation_outlier_details.csv")

    print("\nGeolocation outlier investigation completed.")


if __name__ == "__main__":
    main()
