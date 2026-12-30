
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUTPUT = ROOT / "data" / "processed"

def main():

    df = pd.read_csv(RAW / "olist_order_reviews_dataset.csv")

    duplicate_ids = df[
        df.duplicated("review_id", keep=False)
    ]

    fields_to_check = [
        "review_score",
        "review_comment_title",
        "review_comment_message",
        "review_creation_date",
        "review_answer_timestamp"
    ]

    # Examine whether repeated IDs have consistent attributes
    grouped = duplicate_ids.groupby("review_id")

    summary = grouped.agg(
        record_count=("order_id", "size"),
        unique_orders=("order_id", "nunique"),
        **{
            f"{column}_variations": (
                column,
                lambda values: values.nunique(dropna=False)
            )
            for column in fields_to_check
        }
    )

    print("=" * 65)
    print("ORDERGUARD | REVIEW ANOMALY ANALYSIS")
    print("=" * 65)

    print("\n1. ATTRIBUTE CONSISTENCY")

    for column in fields_to_check:
        variation_column = f"{column}_variations"
        inconsistent = (summary[variation_column] > 1).sum()

        print(
            f"{column}: "
            f"{inconsistent:,} repeated IDs have differing values"
        )

    print("\n2. REVIEW ID GROUP DISTRIBUTION")

    print(
        summary["record_count"]
        .value_counts()
        .sort_index()
        .rename_axis("records_per_review_id")
        .to_string()
    )

    print("\n3. SAMPLE INCONSISTENT REVIEW IDs")

    inconsistent_mask = (
        summary[
            [f"{column}_variations" for column in fields_to_check]
        ] > 1
    ).any(axis=1)

    inconsistent_ids = summary[inconsistent_mask].index

    if len(inconsistent_ids):
        print(
            duplicate_ids[
                duplicate_ids["review_id"].isin(inconsistent_ids)
            ].head(20).to_string(index=False)
        )
    else:
        print("No inconsistent review attributes found.")

    OUTPUT.mkdir(parents=True, exist_ok=True)

    summary.to_csv(
        OUTPUT / "review_anomaly_analysis.csv"
    )

    print("\nReport saved: data/processed/review_anomaly_analysis.csv")
    print("\nAnalysis completed.")


if __name__ == "__main__":
    main()
