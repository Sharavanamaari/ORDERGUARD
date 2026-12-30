
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUTPUT = ROOT / "data" / "processed"


def main():

    print("=" * 65)
    print("ORDERGUARD | REVIEWS DATA PREPARATION")
    print("=" * 65)

    # 1. Load source data
    df = pd.read_csv(RAW / "olist_order_reviews_dataset.csv")

    print(f"\nOriginal records: {len(df):,}")

    # 2. Investigate review IDs
    print("\n1. REVIEW ID VALIDATION")

    print("Missing review IDs:", df["review_id"].isna().sum())
    print(
        "Repeated review ID records:",
        df.duplicated("review_id", keep=False).sum()
    )
    print(
        "Distinct repeated review IDs:",
        df.loc[
            df.duplicated("review_id", keep=False),
            "review_id"
        ].nunique()
    )

    # 3. Validate review scores
    print("\n2. REVIEW SCORE VALIDATION")

    df["review_score"] = pd.to_numeric(
        df["review_score"], errors="coerce"
    )

    invalid_scores = (
        df["review_score"].isna()
        | ~df["review_score"].between(1, 5)
        | (df["review_score"] % 1 != 0)
    )

    print("Missing or invalid scores:", invalid_scores.sum())

    if invalid_scores.any():
        raise ValueError("Invalid review scores detected.")

    print("\nReview score distribution:")
    print(df["review_score"].value_counts().sort_index().to_string())

    # 4. Investigate missing comments
    print("\n3. MISSING COMMENT ANALYSIS")

    print(
        "Missing comment titles:",
        df["review_comment_title"].isna().sum()
    )

    print(
        "Missing comment messages:",
        df["review_comment_message"].isna().sum()
    )

    # 5. Convert review dates
    print("\n4. DATE VALIDATION")

    date_columns = [
        "review_creation_date",
        "review_answer_timestamp"
    ]

    for column in date_columns:
        df[column] = pd.to_datetime(
            df[column], errors="coerce"
        )
        print(f"{column} missing values: {df[column].isna().sum()}")

    # 6. Foreign key validation
    print("\n5. FOREIGN KEY VALIDATION")

    orders = pd.read_csv(
        RAW / "olist_orders_dataset.csv",
        usecols=["order_id"]
    )

    unmatched_orders = (
        ~df["order_id"].isin(orders["order_id"])
    ).sum()

    print("Unmatched order IDs:", unmatched_orders)

    if unmatched_orders > 0:
        raise ValueError("Review foreign key validation failed.")

    # 7. Preserve all source records
    OUTPUT.mkdir(parents=True, exist_ok=True)

    output_path = OUTPUT / "fact_reviews_prepared.csv"

    df.to_csv(output_path, index=False)

    print("\n6. OUTPUT")
    print(f"Saved: {output_path}")
    print(f"Final records saved: {len(df):,}")

    print("\nReviews preparation completed.")


if __name__ == "__main__":
    main()
