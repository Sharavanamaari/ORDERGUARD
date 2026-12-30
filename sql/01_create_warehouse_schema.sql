
USE orderguard_db;

-- =============================================
-- ORDERGUARD | MYSQL WAREHOUSE SCHEMA
-- =============================================

-- 1. DIM_CUSTOMERS
CREATE TABLE dim_customers (
    customer_id VARCHAR(50) NOT NULL,
    customer_unique_id VARCHAR(50),
    customer_zip_code_prefix INT,
    customer_city VARCHAR(100),
    customer_state CHAR(2),
    PRIMARY KEY (customer_id)
) ENGINE=InnoDB;


-- 2. DIM_PRODUCTS
CREATE TABLE dim_products (
    product_id VARCHAR(50) NOT NULL,
    product_category_name VARCHAR(100),
    product_name_lenght INT,
    product_description_lenght INT,
    product_photos_qty INT,
    product_weight_g DECIMAL(12,2),
    product_length_cm DECIMAL(12,2),
    product_height_cm DECIMAL(12,2),
    product_width_cm DECIMAL(12,2),
    product_category_name_english VARCHAR(100),
    PRIMARY KEY (product_id)
) ENGINE=InnoDB;


-- 3. DIM_SELLERS
CREATE TABLE dim_sellers (
    seller_id VARCHAR(50) NOT NULL,
    seller_zip_code_prefix INT,
    seller_city VARCHAR(100),
    seller_state CHAR(2),
    PRIMARY KEY (seller_id)
) ENGINE=InnoDB;


-- 4. DIM_GEOLOCATION
CREATE TABLE dim_geolocation (
    geolocation_zip_code_prefix INT NOT NULL,
    geolocation_state CHAR(2) NOT NULL,
    latitude DECIMAL(12,8) NOT NULL,
    longitude DECIMAL(12,8) NOT NULL,
    valid_coordinate_records INT,
    unique_cities INT,
    flagged_coordinate_records INT,
    geolocation_quality_status VARCHAR(60),
    PRIMARY KEY (
        geolocation_zip_code_prefix,
        geolocation_state
    )
) ENGINE=InnoDB;


-- 5. DIM_DATE
CREATE TABLE dim_date (
    date_key INT NOT NULL,
    full_date DATE NOT NULL,
    year SMALLINT,
    quarter VARCHAR(2),
    month TINYINT,
    month_name VARCHAR(15),
    day TINYINT,
    weekday VARCHAR(15),
    PRIMARY KEY (date_key),
    UNIQUE KEY uq_dim_date_full_date (full_date)
) ENGINE=InnoDB;


-- 6. FACT_ORDERS
CREATE TABLE fact_orders (
    order_id VARCHAR(50) NOT NULL,
    customer_id VARCHAR(50) NOT NULL,
    order_status VARCHAR(30),
    order_purchase_timestamp DATETIME,
    order_approved_at DATETIME,
    order_delivered_carrier_date DATETIME,
    order_delivered_customer_date DATETIME,
    order_estimated_delivery_date DATETIME,
    delivery_eligible BOOLEAN,
    delivery_status VARCHAR(30),
    PRIMARY KEY (order_id),
    CONSTRAINT fk_orders_customers
        FOREIGN KEY (customer_id)
        REFERENCES dim_customers(customer_id)
) ENGINE=InnoDB;


-- 7. FACT_ORDER_ITEMS
CREATE TABLE fact_order_items (
    order_id VARCHAR(50) NOT NULL,
    order_item_id INT NOT NULL,
    product_id VARCHAR(50) NOT NULL,
    seller_id VARCHAR(50) NOT NULL,
    shipping_limit_date DATETIME,
    price DECIMAL(12,2),
    freight_value DECIMAL(12,2),
    item_total_value DECIMAL(12,2),
    PRIMARY KEY (order_id, order_item_id),
    CONSTRAINT fk_items_orders
        FOREIGN KEY (order_id)
        REFERENCES fact_orders(order_id),
    CONSTRAINT fk_items_products
        FOREIGN KEY (product_id)
        REFERENCES dim_products(product_id),
    CONSTRAINT fk_items_sellers
        FOREIGN KEY (seller_id)
        REFERENCES dim_sellers(seller_id)
) ENGINE=InnoDB;


-- 8. FACT_PAYMENTS
CREATE TABLE fact_payments (
    order_id VARCHAR(50) NOT NULL,
    payment_sequential INT NOT NULL,
    payment_type VARCHAR(30),
    payment_installments INT,
    payment_value DECIMAL(12,2),
    PRIMARY KEY (order_id, payment_sequential),
    CONSTRAINT fk_payments_orders
        FOREIGN KEY (order_id)
        REFERENCES fact_orders(order_id)
) ENGINE=InnoDB;


-- 9. FACT_REVIEWS
CREATE TABLE fact_reviews (
    review_id VARCHAR(50) NOT NULL,
    order_id VARCHAR(50) NOT NULL,
    review_score TINYINT,
    review_comment_title TEXT,
    review_comment_message TEXT,
    review_creation_date DATETIME,
    review_answer_timestamp DATETIME,
    CONSTRAINT fk_reviews_orders
        FOREIGN KEY (order_id)
        REFERENCES fact_orders(order_id)
) ENGINE=InnoDB;


-- =============================================
-- SCHEMA CREATION COMPLETE
-- =============================================
