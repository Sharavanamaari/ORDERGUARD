
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUTPUT = ROOT / "data" / "processed"


def main():

    print("=" * 65)
    print("ORDERGUARD | GEOLOCATION INVESTIGATION")
    print("=" * 65)

    # 1. Load source data
    df = pd.read_csv(RAW / "olist_geolocation_dataset.csv")

    print(f"\nOriginal records: {len(df):,}")

    # 2. Exact duplicate analysis
    print("\n1. DUPLICATE ANALYSIS")

    exact_duplicates = df.duplicated().sum()

    print("Exact duplicate rows:", exact_duplicates)
    print("Records after exact duplicate removal would be:",
          len(df.drop_duplicates()))

    # 3. Postal prefix analysis
    print("\n2. POSTAL PREFIX ANALYSIS")

    unique_prefixes = df["geolocation_zip_code_prefix"].nunique()

    print("Unique postal prefixes:", unique_prefixes)

    coordinates_per_prefix = (
        df.groupby("geolocation_zip_code_prefix")
        .size()
    )

    print("Postal prefixes with multiple records:",
          (coordinates_per_prefix > 1).sum())

    print("Maximum records for one postal prefix:",
          coordinates_per_prefix.max())

    # 4. Coordinate variation
    print("\n3. COORDINATE VARIATION")

    coordinate_variation = (
        df.groupby("geolocation_zip_code_prefix")
        .agg(
            unique_latitudes=("geolocation_lat", "nunique"),
            unique_longitudes=("geolocation_lng", "nunique")
        )
    )

    multiple_coordinates = coordinate_variation[
        (coordinate_variation["unique_latitudes"] > 1) |
        (coordinate_variation["unique_longitudes"] > 1)
    ]

    print("Prefixes with coordinate variation:",
          len(multiple_coordinates))

    print("\nSample prefixes with coordinate variation:")
    print(multiple_coordinates.head(10).to_string())

    # 5. Geographic data validation
    print("\n4. GEOGRAPHIC VALUE VALIDATION")

    print("Missing latitude:", df["geolocation_lat"].isna().sum())
    print("Missing longitude:", df["geolocation_lng"].isna().sum())

    invalid_latitude = (
        ~df["geolocation_lat"].between(-90, 90)
    ).sum()

    invalid_longitude = (
        ~df["geolocation_lng"].between(-180, 180)
    ).sum()

    print("Invalid latitude values:", invalid_latitude)
    print("Invalid longitude values:", invalid_longitude)

    # 6. State analysis
    print("\n5. STATE ANALYSIS")

    print(
        df["geolocation_state"]
        .value_counts()
        .head(10)
        .to_string()
    )

    # 7. Save investigation results
    OUTPUT.mkdir(parents=True, exist_ok=True)

    output_path = OUTPUT / "geolocation_investigation.csv"

    multiple_coordinates.to_csv(output_path)

    print("\n6. OUTPUT")
    print(f"Saved: {output_path}")

    print("\nGeolocation investigation completed.")


if __name__ == "__main__":
    main()
