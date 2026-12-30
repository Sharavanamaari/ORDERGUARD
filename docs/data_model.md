
# ORDERGUARD — Data Warehouse Model

## 1. Architecture

ORDERGUARD uses a dimensional data model.
Raw CSV files remain unchanged. Validated and transformed
data will be stored separately.

## 2. Fact Tables

### fact_orders
**Grain:** One row per order.

Contains:
- order_id
- customer_id
- order_status
- order_purchase_timestamp
- order_approved_at
- order_delivered_carrier_date
- order_delivered_customer_date
- order_estimated_delivery_date

Purpose:
Analyze order volume, delivery performance, cancellations
and order lifecycle.

### fact_order_items
**Grain:** One row per order item.

Natural key:
- order_id
- order_item_id

Contains:
- product_id
- seller_id
- price
- freight_value
- shipping_limit_date

Purpose:
Analyze product sales, seller performance and freight charges.

### fact_payments
**Grain:** One row per payment sequence within an order.

Natural key:
- order_id
- payment_sequential

Contains:
- payment_type
- payment_installments
- payment_value

Purpose:
Analyze payment methods, installments and payment values.

### fact_reviews
**Grain:** One row per source review record.

Contains:
- source review_id
- order_id
- review_score
- review_comment_title
- review_comment_message
- review_creation_date
- review_answer_timestamp

Important:
review_id is not unique in the source dataset.
Repeated IDs have identical review attributes but belong
to different orders. Preserve records and investigate further.
Use a warehouse-generated surrogate key if required.

## 3. Dimension Tables

### dim_customers
- customer_id
- customer_unique_id
- customer_city
- customer_state
- customer_zip_code_prefix

### dim_products
- product_id
- product_category_name
- product dimensions and weight

### dim_sellers
- seller_id
- seller_city
- seller_state
- seller_zip_code_prefix

### dim_date
- date_key
- full_date
- year
- quarter
- month
- month_name
- day
- weekday

## 4. Relationships

- fact_orders → dim_customers through customer_id
- fact_order_items → dim_products through product_id
- fact_order_items → dim_sellers through seller_id
- fact_orders → fact_order_items through order_id
- fact_orders → fact_payments through order_id
- fact_orders → fact_reviews through order_id

Use one-to-many relationships wherever the table grains support them.

Do not directly join order items, payments and reviews into
one flat table. This can multiply rows and inflate totals.

## 5. Key Business Metric

Late Delivery Rate:

Late delivered orders / Eligible delivered orders × 100

Eligible delivered orders:
- order_status = delivered
- actual delivery timestamp is available
- estimated delivery timestamp is available

An order is late when actual delivery is later than
the estimated delivery timestamp.

Orders without required timestamps must be reported
separately, not silently included in the denominator.

## 6. Data Quality Principles

- Never modify raw source files.
- Preserve source records during investigation.
- Document all cleaning and transformation rules.
- Validate primary and foreign keys.
- Prevent join fan-out.
- Separate observed facts from assumptions.
