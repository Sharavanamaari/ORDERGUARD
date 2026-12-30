
import os
from pathlib import Path
from decimal import Decimal

import pandas as pd
import mysql.connector
from dotenv import load_dotenv


# ============================================================
# ORDERGUARD | MYSQL WAREHOUSE DATA LOADER
# ============================================================

ROOT = Path(__file__).resolve().parent.parent
PROCESSED = ROOT / "data" / "processed"

BATCH_SIZE = 2000


# ============================================================
# TABLE CONFIGURATION
# ============================================================

TABLES = [

    {
        "table": "dim_customers",
        "file": "dim_customers_prepared.csv",
        "columns": [
            "customer_id", "customer_unique_id",
            "customer_zip_code_prefix", "customer_city",
            "customer_state"
        ],
        "types": {
            "customer_zip_code_prefix": "int"
        }
    },

    {
        "table": "dim_products",
        "file": "dim_products_prepared.csv",
        "columns": [
            "product_id", "product_category_name",
            "product_name_lenght", "product_description_lenght",
            "product_photos_qty", "product_weight_g",
            "product_length_cm", "product_height_cm",
            "product_width_cm", "product_category_name_english"
        ],
        "types": {
            "product_name_lenght": "int",
            "product_description_lenght": "int",
            "product_photos_qty": "int",
            "product_weight_g": "decimal",
            "product_length_cm": "decimal",
            "product_height_cm": "decimal",
            "product_width_cm": "decimal"
        }
    },

    {
        "table": "dim_sellers",
        "file": "dim_sellers_prepared.csv",
        "columns": [
            "seller_id", "seller_zip_code_prefix",
            "seller_city", "seller_state"
        ],
        "types": {
            "seller_zip_code_prefix": "int"
        }
    },

    {
        "table": "dim_geolocation",
        "file": "dim_geolocation_prepared.csv",
        "columns": [
            "geolocation_zip_code_prefix", "geolocation_state",
            "latitude", "longitude", "valid_coordinate_records",
            "unique_cities", "flagged_coordinate_records",
            "geolocation_quality_status"
        ],
        "types": {
            "geolocation_zip_code_prefix": "int",
            "latitude": "decimal",
            "longitude": "decimal",
            "valid_coordinate_records": "int",
            "unique_cities": "int",
            "flagged_coordinate_records": "int"
        }
    },

    {
        "table": "dim_date",
        "file": "dim_date_prepared.csv",
        "columns": [
            "date_key", "full_date", "year", "quarter",
            "month", "month_name", "day", "weekday"
        ],
        "types": {
            "date_key": "int",
            "full_date": "date",
            "year": "int",
            "month": "int",
            "day": "int"
        }
    },

    {
        "table": "fact_orders",
        "file": "fact_orders_prepared.csv",
        "columns": [
            "order_id", "customer_id", "order_status",
            "order_purchase_timestamp", "order_approved_at",
            "order_delivered_carrier_date",
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
            "delivery_eligible", "delivery_status"
        ],
        "types": {
            "order_purchase_timestamp": "datetime",
            "order_approved_at": "datetime",
            "order_delivered_carrier_date": "datetime",
            "order_delivered_customer_date": "datetime",
            "order_estimated_delivery_date": "datetime",
            "delivery_eligible": "bool"
        }
    },

    {
        "table": "fact_order_items",
        "file": "fact_order_items_prepared.csv",
        "columns": [
            "order_id", "order_item_id", "product_id",
            "seller_id", "shipping_limit_date",
            "price", "freight_value", "item_total_value"
        ],
        "types": {
            "order_item_id": "int",
            "shipping_limit_date": "datetime",
            "price": "decimal",
            "freight_value": "decimal",
            "item_total_value": "decimal"
        }
    },

    {
        "table": "fact_payments",
        "file": "fact_payments_prepared.csv",
        "columns": [
            "order_id", "payment_sequential", "payment_type",
            "payment_installments", "payment_value"
        ],
        "types": {
            "payment_sequential": "int",
            "payment_installments": "int",
            "payment_value": "decimal"
        }
    },

    {
        "table": "fact_reviews",
        "file": "fact_reviews_prepared.csv",
        "columns": [
            "review_id", "order_id", "review_score",
            "review_comment_title", "review_comment_message",
            "review_creation_date", "review_answer_timestamp"
        ],
        "types": {
            "review_score": "int",
            "review_creation_date": "datetime",
            "review_answer_timestamp": "datetime"
        }
    }
]


# ============================================================
# VALUE CONVERSION
# ============================================================

def convert_value(value, data_type):

    if pd.isna(value):
        return None

    if data_type == "int":
        return int(value)

    if data_type == "decimal":
        return Decimal(str(value))

    if data_type == "bool":
        return int(bool(value))

    if data_type == "date":
        return value.date()

    if data_type == "datetime":
        return value.to_pydatetime()

    return str(value)


# ============================================================
# MAIN LOADING FUNCTION
# ============================================================

def main():

    load_dotenv()

    connection = None
    cursor = None

    try:

        print("=" * 65)
        print("ORDERGUARD | MYSQL WAREHOUSE DATA LOADING")
        print("=" * 65)

        # ----------------------------------------------------
        # 1. DATABASE CONNECTION
        # ----------------------------------------------------

        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            port=int(os.getenv("DB_PORT", 3306)),
            database=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD")
        )

        # Allow preliminary SELECT queries outside transaction.
        connection.autocommit = True

        cursor = connection.cursor()

        print("\n1. DATABASE CONNECTION")
        print("Connected to:", os.getenv("DB_NAME"))

        # ----------------------------------------------------
        # 2. SOURCE FILE VALIDATION
        # ----------------------------------------------------

        print("\n2. SOURCE FILE VALIDATION")

        for config in TABLES:

            filepath = PROCESSED / config["file"]

            if not filepath.exists():
                raise FileNotFoundError(
                    f"Source file not found: {filepath}"
                )

            source_columns = list(
                pd.read_csv(filepath, nrows=0).columns
            )

            if source_columns != config["columns"]:
                raise ValueError(
                    f"Column mismatch in {config['file']}"
                )

            print("Verified:", config["file"])

        # ----------------------------------------------------
        # 3. DESTINATION TABLE VALIDATION
        # ----------------------------------------------------

        print("\n3. DESTINATION TABLE VALIDATION")

        for config in TABLES:

            cursor.execute(
                f"SELECT COUNT(*) FROM `{config['table']}`"
            )

            existing_rows = cursor.fetchone()[0]

            if existing_rows != 0:
                raise RuntimeError(
                    f"{config['table']} is not empty. "
                    "Loading stopped to prevent duplicates."
                )

            print(config["table"], "| Empty | PASS")

        # ----------------------------------------------------
        # 4. START ONE TRANSACTION
        # ----------------------------------------------------

        connection.start_transaction()

        print("\n4. DATA LOADING")

        total_loaded = 0
        loaded_counts = {}

        # ----------------------------------------------------
        # 5. LOAD ALL NINE TABLES
        # ----------------------------------------------------

        for config in TABLES:

            table = config["table"]
            filepath = PROCESSED / config["file"]
            columns = config["columns"]
            types = config["types"]

            column_sql = ", ".join(
                f"`{column}`" for column in columns
            )

            placeholders = ", ".join(
                ["%s"] * len(columns)
            )

            insert_sql = (
                f"INSERT INTO `{table}` "
                f"({column_sql}) VALUES ({placeholders})"
            )

            table_loaded = 0

            # Read the CSV in manageable chunks.
            for chunk in pd.read_csv(
                filepath,
                chunksize=BATCH_SIZE
            ):

                # Convert date/time columns in batches.
                # This is much faster than parsing every
                # individual timestamp separately.

                for column, data_type in types.items():

                    if data_type in ("date", "datetime"):

                        chunk[column] = pd.to_datetime(
                            chunk[column],
                            errors="raise"
                        )

                rows = []

                # Convert each row into MySQL-compatible values.
                for row in chunk[columns].itertuples(
                    index=False,
                    name=None
                ):

                    converted = tuple(
                        convert_value(
                            value,
                            types.get(column, "string")
                        )
                        for column, value in zip(columns, row)
                    )

                    rows.append(converted)

                # Insert the current batch.
                if rows:

                    cursor.executemany(
                        insert_sql,
                        rows
                    )

                    table_loaded += len(rows)

            total_loaded += table_loaded
            loaded_counts[table] = table_loaded

            print(
                f"{table:22} | "
                f"Loaded: {table_loaded:>9,}"
            )

        # ----------------------------------------------------
        # 6. DATABASE ROW COUNT VALIDATION
        # ----------------------------------------------------

        print("\n5. DATABASE ROW COUNT VALIDATION")

        for config in TABLES:

            table = config["table"]

            cursor.execute(
                f"SELECT COUNT(*) FROM `{table}`"
            )

            actual_count = cursor.fetchone()[0]
            expected_count = loaded_counts[table]

            if actual_count != expected_count:

                raise RuntimeError(
                    f"Row count mismatch in {table}. "
                    f"Expected {expected_count}, "
                    f"found {actual_count}."
                )

            print(
                f"{table:22} | "
                f"Database rows: {actual_count:>9,} | PASS"
            )

        # ----------------------------------------------------
        # 7. COMMIT TRANSACTION
        # ----------------------------------------------------

        connection.commit()

        print("\n" + "=" * 65)
        print("WAREHOUSE DATA LOADING SUCCESSFUL")
        print("Total source rows loaded:", f"{total_loaded:,}")
        print("All nine tables validated successfully.")
        print("=" * 65)

    except Exception as error:

        if connection and connection.is_connected():

            if connection.in_transaction:
                connection.rollback()
                print("\nTRANSACTION ROLLED BACK.")

        print("\nWAREHOUSE LOADING FAILED:")
        print(error)

        raise

    finally:

        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()
            print("Database connection closed.")


# ============================================================
# SCRIPT ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()
