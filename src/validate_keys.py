
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"

def load_file(filename, columns):
    return pd.read_csv(RAW / filename, usecols=columns)


def check_unique(df, columns, table_name):
    duplicates = df.duplicated(subset=columns).sum()
    nulls = df[columns].isna().sum().sum()

    print(f"\n{table_name}")
    print(f"Key columns: {columns}")
    print(f"Duplicate key records: {duplicates:,}")
    print(f"Null key values: {nulls:,}")

    return duplicates, nulls


def check_foreign_key(child, child_col, parent, parent_col, relationship):
    child_values = set(child[child_col].dropna())
    parent_values = set(parent[parent_col].dropna())

    missing = child_values - parent_values

    print(f"\n{relationship}")
    print(f"Unmatched values: {len(missing):,}")


def main():

    print("=" * 60)
    print("ORDERGUARD | KEY & RELATIONSHIP VALIDATION")
    print("=" * 60)

    customers = load_file(
        "olist_customers_dataset.csv", ["customer_id"]
    )

    orders = load_file(
        "olist_orders_dataset.csv",
        ["order_id", "customer_id"]
    )

    items = load_file(
        "olist_order_items_dataset.csv",
        ["order_id", "order_item_id", "product_id", "seller_id"]
    )

    products = load_file(
        "olist_products_dataset.csv", ["product_id"]
    )

    sellers = load_file(
        "olist_sellers_dataset.csv", ["seller_id"]
    )

    payments = load_file(
        "olist_order_payments_dataset.csv",
        ["order_id", "payment_sequential"]
    )

    reviews = load_file(
        "olist_order_reviews_dataset.csv",
        ["review_id", "order_id"]
    )

    # Primary and composite key checks
    check_unique(customers, ["customer_id"], "CUSTOMERS")
    check_unique(orders, ["order_id"], "ORDERS")
    check_unique(products, ["product_id"], "PRODUCTS")
    check_unique(sellers, ["seller_id"], "SELLERS")
    check_unique(items, ["order_id", "order_item_id"], "ORDER ITEMS")
    check_unique(
        payments,
        ["order_id", "payment_sequential"],
        "PAYMENTS"
    )
    check_unique(reviews, ["review_id"], "REVIEWS")

    # Foreign key relationship checks
    check_foreign_key(
        orders, "customer_id",
        customers, "customer_id",
        "ORDERS -> CUSTOMERS"
    )

    check_foreign_key(
        items, "order_id",
        orders, "order_id",
        "ORDER ITEMS -> ORDERS"
    )

    check_foreign_key(
        items, "product_id",
        products, "product_id",
        "ORDER ITEMS -> PRODUCTS"
    )

    check_foreign_key(
        items, "seller_id",
        sellers, "seller_id",
        "ORDER ITEMS -> SELLERS"
    )

    check_foreign_key(
        payments, "order_id",
        orders, "order_id",
        "PAYMENTS -> ORDERS"
    )

    check_foreign_key(
        reviews, "order_id",
        orders, "order_id",
        "REVIEWS -> ORDERS"
    )

    print("\n" + "=" * 60)
    print("RELATIONSHIP VALIDATION COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    main()
