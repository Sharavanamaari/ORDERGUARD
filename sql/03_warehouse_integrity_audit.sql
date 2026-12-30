
USE orderguard_db;

-- =========================================================
-- ORDERGUARD | WAREHOUSE INTEGRITY AUDIT
-- =========================================================

SELECT 'ORDERGUARD WAREHOUSE INTEGRITY AUDIT' AS audit_title;


-- =========================================================
-- 1. TABLE ROW COUNT AUDIT
-- =========================================================

SELECT '1. TABLE ROW COUNTS' AS audit_section;

SELECT 'dim_customers' AS table_name, COUNT(*) AS total_rows
FROM dim_customers
UNION ALL
SELECT 'dim_products', COUNT(*) FROM dim_products
UNION ALL
SELECT 'dim_sellers', COUNT(*) FROM dim_sellers
UNION ALL
SELECT 'dim_geolocation', COUNT(*) FROM dim_geolocation
UNION ALL
SELECT 'dim_date', COUNT(*) FROM dim_date
UNION ALL
SELECT 'fact_orders', COUNT(*) FROM fact_orders
UNION ALL
SELECT 'fact_order_items', COUNT(*) FROM fact_order_items
UNION ALL
SELECT 'fact_payments', COUNT(*) FROM fact_payments
UNION ALL
SELECT 'fact_reviews', COUNT(*) FROM fact_reviews;


-- =========================================================
-- 2. PRIMARY KEY DUPLICATE AUDIT
-- =========================================================

SELECT '2. PRIMARY KEY DUPLICATE AUDIT' AS audit_section;

SELECT
    COUNT(*) AS total_rows,
    COUNT(DISTINCT customer_id) AS unique_keys,
    COUNT(*) - COUNT(DISTINCT customer_id) AS duplicate_keys
FROM dim_customers;

SELECT
    COUNT(*) AS total_rows,
    COUNT(DISTINCT product_id) AS unique_keys,
    COUNT(*) - COUNT(DISTINCT product_id) AS duplicate_keys
FROM dim_products;

SELECT
    COUNT(*) AS total_rows,
    COUNT(DISTINCT seller_id) AS unique_keys,
    COUNT(*) - COUNT(DISTINCT seller_id) AS duplicate_keys
FROM dim_sellers;

SELECT
    COUNT(*) AS total_rows,
    COUNT(DISTINCT date_key) AS unique_keys,
    COUNT(*) - COUNT(DISTINCT date_key) AS duplicate_keys
FROM dim_date;

SELECT
    COUNT(*) AS total_rows,
    COUNT(DISTINCT order_id) AS unique_keys,
    COUNT(*) - COUNT(DISTINCT order_id) AS duplicate_keys
FROM fact_orders;

SELECT
    COUNT(*) AS total_rows,
    COUNT(DISTINCT order_id, order_item_id) AS unique_keys,
    COUNT(*) - COUNT(DISTINCT order_id, order_item_id)
        AS duplicate_keys
FROM fact_order_items;

SELECT
    COUNT(*) AS total_rows,
    COUNT(DISTINCT order_id, payment_sequential) AS unique_keys,
    COUNT(*) - COUNT(DISTINCT order_id, payment_sequential)
        AS duplicate_keys
FROM fact_payments;

SELECT
    COUNT(*) AS total_rows,
    COUNT(DISTINCT review_record_key) AS unique_keys,
    COUNT(*) - COUNT(DISTINCT review_record_key)
        AS duplicate_keys
FROM fact_reviews;


-- =========================================================
-- 3. FOREIGN KEY ORPHAN AUDIT
-- =========================================================

SELECT '3. FOREIGN KEY ORPHAN AUDIT' AS audit_section;

-- Orders to customers
SELECT COUNT(*) AS unmatched_customers
FROM fact_orders f
LEFT JOIN dim_customers d
    ON f.customer_id = d.customer_id
WHERE d.customer_id IS NULL;

-- Order items to orders
SELECT COUNT(*) AS unmatched_orders
FROM fact_order_items f
LEFT JOIN fact_orders o
    ON f.order_id = o.order_id
WHERE o.order_id IS NULL;

-- Order items to products
SELECT COUNT(*) AS unmatched_products
FROM fact_order_items f
LEFT JOIN dim_products d
    ON f.product_id = d.product_id
WHERE d.product_id IS NULL;

-- Order items to sellers
SELECT COUNT(*) AS unmatched_sellers
FROM fact_order_items f
LEFT JOIN dim_sellers d
    ON f.seller_id = d.seller_id
WHERE d.seller_id IS NULL;

-- Payments to orders
SELECT COUNT(*) AS unmatched_payment_orders
FROM fact_payments f
LEFT JOIN fact_orders o
    ON f.order_id = o.order_id
WHERE o.order_id IS NULL;

-- Reviews to orders
SELECT COUNT(*) AS unmatched_review_orders
FROM fact_reviews f
LEFT JOIN fact_orders o
    ON f.order_id = o.order_id
WHERE o.order_id IS NULL;


-- =========================================================
-- 4. NULL VALUE AUDIT
-- =========================================================

SELECT '4. NULL VALUE AUDIT' AS audit_section;

SELECT
    SUM(customer_id IS NULL) AS missing_customer_ids,
    SUM(customer_unique_id IS NULL) AS missing_unique_ids
FROM dim_customers;

SELECT
    SUM(product_id IS NULL) AS missing_product_ids
FROM dim_products;

SELECT
    SUM(seller_id IS NULL) AS missing_seller_ids
FROM dim_sellers;

SELECT
    SUM(order_id IS NULL) AS missing_order_ids,
    SUM(customer_id IS NULL) AS missing_customer_ids
FROM fact_orders;

SELECT
    SUM(order_id IS NULL) AS missing_order_ids,
    SUM(product_id IS NULL) AS missing_product_ids,
    SUM(seller_id IS NULL) AS missing_seller_ids
FROM fact_order_items;


-- =========================================================
-- 5. FACT TABLE GRAIN AUDIT
-- =========================================================

SELECT '5. FACT TABLE GRAIN AUDIT' AS audit_section;

-- Orders: one row per order
SELECT
    COUNT(*) AS order_records,
    COUNT(DISTINCT order_id) AS distinct_orders
FROM fact_orders;

-- Order items: one row per order item
SELECT
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id, order_item_id) AS distinct_order_items
FROM fact_order_items;

-- Payments: one row per payment sequence per order
SELECT
    COUNT(*) AS payment_records,
    COUNT(DISTINCT order_id, payment_sequential)
        AS distinct_payments
FROM fact_payments;

-- Reviews: one row per source review record
SELECT
    COUNT(*) AS review_records,
    COUNT(DISTINCT review_record_key) AS distinct_review_records,
    COUNT(DISTINCT review_id) AS distinct_source_review_ids
FROM fact_reviews;


-- =========================================================
-- 6. BUSINESS VALUE VALIDATION
-- =========================================================

SELECT '6. BUSINESS VALUE VALIDATION' AS audit_section;

SELECT
    ROUND(SUM(price), 2) AS total_product_sales,
    ROUND(SUM(freight_value), 2) AS total_freight,
    ROUND(SUM(item_total_value), 2) AS total_item_value
FROM fact_order_items;

SELECT
    ROUND(SUM(payment_value), 2) AS total_payment_value,
    COUNT(*) AS payment_records
FROM fact_payments;


-- =========================================================
-- 7. DELIVERY PERFORMANCE VALIDATION
-- =========================================================

SELECT '7. DELIVERY PERFORMANCE VALIDATION' AS audit_section;

SELECT
    COUNT(*) AS total_orders,
    SUM(delivery_eligible = 1) AS eligible_delivered_orders,
    SUM(delivery_status = 'Late') AS late_orders,
    SUM(delivery_status = 'On Time') AS on_time_orders,
    SUM(delivery_status = 'Missing Timestamp')
        AS missing_timestamp_orders,
    ROUND(
        100.0 * SUM(delivery_status = 'Late')
        / NULLIF(SUM(delivery_eligible = 1), 0),
        2
    ) AS late_delivery_rate_pct
FROM fact_orders;


-- =========================================================
-- END OF AUDIT
-- =========================================================

SELECT 'WAREHOUSE INTEGRITY AUDIT COMPLETED' AS audit_status;
