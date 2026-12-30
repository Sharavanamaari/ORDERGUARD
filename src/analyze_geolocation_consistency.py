
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUTPUT = ROOT / "data" / "processed"


def main():

    print("=" * 65)
    print("ORDERGUARD | GEOLOCATION CONSISTENCY ANALYSIS")
    print("=" * 65)

    # 1. Load source data
    df = pd.read_csv(RAW / "olist_geolocation_dataset.csv")

    print(f"\nOriginal records: {len(df):,}")

    # 2. Remove exact duplicates for investigation only
    clean = df.drop_duplicates().copy()

    print("\n1. EXACT DUPLICATE REMOVAL")
    print("Records after exact deduplication:", len(clean))
    print("Records removed:", len(df) - len(clean))

    # 3. Analyze each postal prefix
    print("\n2. POSTAL PREFIX CONSISTENCY")

    summary = (
        clean.groupby("geolocation_zip_code_prefix")
        .agg(
            record_count=("geolocation_zip_code_prefix", "size"),
            unique_states=("geolocation_state", "nunique"),
            state=("geolocation_state", "first"),
            min_latitude=("geolocation_lat", "min"),
            max_latitude=("geolocation_lat", "max"),
            min_longitude=("geolocation_lng", "min"),
            max_longitude=("geolocation_lng", "max"),
            unique_latitudes=("geolocation_lat", "nunique"),
            unique_longitudes=("geolocation_lng", "nunique")
        )
        .reset_index()
    )

    print("Unique postal prefixes:", len(summary))

    print(
        "Prefixes appearing in multiple states:",
        (summary["unique_states"] > 1).sum()
    )

    print(
        "Prefixes with multiple coordinate pairs:",
        (
            (summary["unique_latitudes"] > 1) |
            (summary["unique_longitudes"] > 1)
        ).sum()
    )

    # 4. Coordinate spread
    print("\n3. COORDINATE SPREAD")

    summary["latitude_range"] = (
        summary["max_latitude"] - summary["min_latitude"]
    )

    summary["longitude_range"] = (
        summary["max_longitude"] - summary["min_longitude"]
    )

    print("\nTop 10 prefixes by latitude range:")

    print(
        summary.nlargest(10, "latitude_range")[
            [
                "geolocation_zip_code_prefix",
                "record_count",
                "state",
                "latitude_range",
                "longitude_range"
            ]
        ].to_string(index=False)
    )

    print("\n4. RECORD DISTRIBUTION")

    print("Average records per prefix:",
          round(summary["record_count"].mean(), 2))

    print("Median records per prefix:",
          summary["record_count"].median())

    print("Maximum records per prefix:",
          summary["record_count"].max())

    # 5. Save full diagnostic results
    OUTPUT.mkdir(parents=True, exist_ok=True)

    output_path = (
        OUTPUT / "geolocation_consistency_analysis.csv"
    )

    summary.to_csv(output_path, index=False)

    print("\n5. OUTPUT")
    print(f"Saved: {output_path}")

    print("\nGeolocation consistency analysis completed.")


if __name__ == "__main__":
    main()
