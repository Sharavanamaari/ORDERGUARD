
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
FILE = ROOT / "data" / "raw" / "olist_order_reviews_dataset.csv"


def main():

    reviews = pd.read_csv(FILE)

    print("=" * 65)
    print("ORDERGUARD | REVIEW ID INVESTIGATION")
    print("=" * 65)

    # 1. Find repeated review IDs
    duplicate_rows = reviews[
        reviews.duplicated(subset=["review_id"], keep=False)
    ].sort_values("review_id")

    print("\n1. OVERALL DUPLICATE SUMMARY")
    print("Total review records:", len(reviews))
    print("Rows with repeated review IDs:", len(duplicate_rows))
    print(
        "Distinct repeated review IDs:",
        duplicate_rows["review_id"].nunique()
    )

    # 2. Analyze each repeated review ID
    summary = (
        duplicate_rows.groupby("review_id")
        .agg(
            record_count=("order_id", "size"),
            unique_orders=("order_id", "nunique"),
            unique_scores=("review_score", "nunique"),
            unique_messages=("review_comment_message", "nunique")
        )
        .sort_values("record_count", ascending=False)
    )

    print("\n2. REPEATED REVIEW ID GROUPS")
    print(summary.head(15).to_string())

    # 3. Check repeated review ID + order combinations
    repeated_pairs = reviews[
        reviews.duplicated(
            subset=["review_id", "order_id"],
            keep=False
        )
    ]

    print("\n3. REPEATED REVIEW ID + ORDER PAIRS")
    print("Repeated rows:", len(repeated_pairs))
    print(
        "Distinct repeated pairs:",
        repeated_pairs[["review_id", "order_id"]]
        .drop_duplicates().shape[0]
    )

    # 4. Check exact duplicate records
    print("\n4. EXACT DUPLICATE RECORDS")
    print("Exact duplicate rows:", reviews.duplicated().sum())

    # 5. Show sample records for investigation
    print("\n5. SAMPLE REPEATED REVIEW RECORDS")

    if not duplicate_rows.empty:
        print(
            duplicate_rows[
                [
                    "review_id",
                    "order_id",
                    "review_score",
                    "review_comment_title",
                    "review_comment_message"
                ]
            ].head(20).to_string(index=False)
        )

    # 6. Save investigation reports
    output = ROOT / "data" / "processed"
    output.mkdir(parents=True, exist_ok=True)

    summary.to_csv(output / "duplicate_review_summary.csv")
    duplicate_rows.to_csv(
        output / "duplicate_review_records.csv",
        index=False
    )

    print("\nInvestigation reports saved in data/processed.")
    print("\nReview investigation completed.")


if __name__ == "__main__":
    main()
