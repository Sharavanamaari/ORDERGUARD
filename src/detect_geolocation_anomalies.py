
from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUTPUT = ROOT / "data" / "processed"


def haversine_km(lat1, lon1, lat2, lon2):

    earth_radius = 6371.0

    lat1 = np.radians(lat1)
    lon1 = np.radians(lon1)
    lat2 = np.radians(lat2)
    lon2 = np.radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        np.sin(dlat / 2) ** 2
        + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
    )

    return 2 * earth_radius * np.arcsin(np.sqrt(a))


def main():

    print("=" * 65)
    print("ORDERGUARD | GEOLOCATION ANOMALY DETECTION")
    print("=" * 65)

    df = pd.read_csv(RAW / "olist_geolocation_dataset.csv")

    original_count = len(df)

    # Remove exact duplicates for analytical investigation
    df = df.drop_duplicates().copy()

    print("\nOriginal records:", original_count)
    print("After exact deduplication:", len(df))

    # 1. Calculate median coordinate per postal prefix and state
    print("\n1. REFERENCE COORDINATE CALCULATION")

    grouped = df.groupby(
        ["geolocation_zip_code_prefix", "geolocation_state"]
    )

    df["reference_lat"] = grouped["geolocation_lat"].transform("median")
    df["reference_lng"] = grouped["geolocation_lng"].transform("median")

    # 2. Calculate distance from reference coordinate
    print("\n2. DISTANCE CALCULATION")

    df["distance_from_median_km"] = haversine_km(
        df["geolocation_lat"],
        df["geolocation_lng"],
        df["reference_lat"],
        df["reference_lng"]
    )

    threshold_km = 50

    df["investigation_flag"] = np.where(
        df["distance_from_median_km"] > threshold_km,
        "Investigate",
        "Within threshold"
    )

    suspicious = df[
        df["investigation_flag"] == "Investigate"
    ].copy()

    print("Investigation threshold:", threshold_km, "km")
    print("Records flagged:", len(suspicious))
    print(
        "Percentage flagged:",
        round(len(suspicious) / len(df) * 100, 2), "%"
    )

    # 3. Review most suspicious records
    print("\n3. TOP 20 SUSPICIOUS RECORDS")

    columns = [
        "geolocation_zip_code_prefix",
        "geolocation_state",
        "geolocation_city",
        "geolocation_lat",
        "geolocation_lng",
        "distance_from_median_km"
    ]

    print(
        suspicious.sort_values(
            "distance_from_median_km",
            ascending=False
        )[columns].head(20).to_string(index=False)
    )

    # 4. Summary by state
    print("\n4. STATE-LEVEL ANOMALY SUMMARY")

    state_summary = (
        df.groupby("geolocation_state")
        .agg(
            total_records=("investigation_flag", "size"),
            flagged_records=(
                "investigation_flag",
                lambda x: (x == "Investigate").sum()
            )
        )
        .reset_index()
    )

    state_summary["flagged_percentage"] = (
        state_summary["flagged_records"]
        / state_summary["total_records"] * 100
    ).round(2)

    print(
        state_summary.sort_values(
            "flagged_records",
            ascending=False
        ).to_string(index=False)
    )

    # 5. Save diagnostic outputs
    OUTPUT.mkdir(parents=True, exist_ok=True)

    suspicious.to_csv(
        OUTPUT / "geolocation_suspicious_records.csv",
        index=False
    )

    state_summary.to_csv(
        OUTPUT / "geolocation_anomaly_summary.csv",
        index=False
    )

    print("\n5. OUTPUT")
    print("Saved: geolocation_suspicious_records.csv")
    print("Saved: geolocation_anomaly_summary.csv")

    print("\nGeolocation anomaly detection completed.")
    print("No source records were deleted.")


if __name__ == "__main__":
    main()
