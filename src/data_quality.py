
from pathlib import Path
import pandas as pd

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw"
OUTPUT_PATH = PROJECT_ROOT / "data" / "processed"

OUTPUT_PATH.mkdir(parents=True, exist_ok=True)


def inspect_datasets():

    print("=" * 65)
    print("ORDERGUARD | DATASET INVENTORY")
    print("=" * 65)

    csv_files = sorted(RAW_DATA_PATH.glob("*.csv"))

    if not csv_files:
        print("ERROR: No CSV files found in data/raw.")
        return

    inventory = []

    for file in csv_files:

        print(f"\nInspecting: {file.name}")

        try:
            df = pd.read_csv(file)

            rows, columns = df.shape
            missing = int(df.isna().sum().sum())
            duplicates = int(df.duplicated().sum())
            memory_mb = round(
                df.memory_usage(deep=True).sum() / (1024 ** 2), 2
            )

            inventory.append({
                "file_name": file.name,
                "row_count": rows,
                "column_count": columns,
                "missing_cells": missing,
                "duplicate_rows": duplicates,
                "memory_mb": memory_mb
            })

            print(f"Rows: {rows:,}")
            print(f"Columns: {columns}")
            print(f"Missing cells: {missing:,}")
            print(f"Duplicate rows: {duplicates:,}")
            print(f"Memory usage: {memory_mb} MB")

        except Exception as error:
            print(f"ERROR: {error}")

    if inventory:

        report = pd.DataFrame(inventory)

        report_path = OUTPUT_PATH / "dataset_inventory.csv"
        report.to_csv(report_path, index=False)

        print("\n" + "=" * 65)
        print("INVENTORY SUMMARY")
        print("=" * 65)

        print(report.to_string(index=False))
        print(f"\nInventory saved to: {report_path}")


if __name__ == "__main__":
    inspect_datasets()
