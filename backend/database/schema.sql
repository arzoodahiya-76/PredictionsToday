BEGIN;

CREATE TABLE IF NOT EXISTS categories (
    product_category_name TEXT PRIMARY KEY,
    product_category_name_english TEXT
);

CREATE TABLE IF NOT EXISTS customers (
    customer_id TEXT PRIMARY KEY,
    customer_unique_id TEXT NOT NULL,
    customer_zip_code_prefix VARCHAR(5),
    customer_city TEXT,
    customer_state TEXT
);

CREATE TABLE IF NOT EXISTS sellers (
    seller_id TEXT PRIMARY KEY,
    seller_zip_code_prefix VARCHAR(5),
    seller_city TEXT,
    seller_state TEXT
);

CREATE TABLE IF NOT EXISTS products (
    product_id TEXT PRIMARY KEY,
    product_category_name TEXT,
    product_name_length INTEGER,
    product_description_length INTEGER,
    product_photos_qty INTEGER,
    product_weight_g NUMERIC(12, 2),
    product_length_cm NUMERIC(12, 2),
    product_height_cm NUMERIC(12, 2),
    product_width_cm NUMERIC(12, 2)
);

CREATE TABLE IF NOT EXISTS orders (
    order_id TEXT PRIMARY KEY,

    customer_id TEXT NOT NULL
        REFERENCES customers(customer_id),

    order_status TEXT NOT NULL,

    order_purchase_timestamp TIMESTAMP NOT NULL,
    order_approved_at TIMESTAMP,
    order_delivered_carrier_date TIMESTAMP,
    order_delivered_customer_date TIMESTAMP,
    order_estimated_delivery_date TIMESTAMP
);

CREATE TABLE IF NOT EXISTS order_items (
    order_id TEXT NOT NULL
        REFERENCES orders(order_id),

    order_item_id INTEGER NOT NULL,

    product_id TEXT NOT NULL
        REFERENCES products(product_id),

    seller_id TEXT NOT NULL
        REFERENCES sellers(seller_id),

    shipping_limit_date TIMESTAMP,

    price NUMERIC(12, 2) NOT NULL
        CHECK (price >= 0),

    freight_value NUMERIC(12, 2) NOT NULL
        CHECK (freight_value >= 0),

    PRIMARY KEY (order_id, order_item_id)
);

CREATE TABLE IF NOT EXISTS payments (
    order_id TEXT NOT NULL
        REFERENCES orders(order_id),

    payment_sequential INTEGER NOT NULL,
    payment_type TEXT,

    payment_installments INTEGER
        CHECK (payment_installments >= 0),

    payment_value NUMERIC(12, 2)
        CHECK (payment_value >= 0),

    PRIMARY KEY (order_id, payment_sequential)
);

CREATE TABLE IF NOT EXISTS reviews (
    id BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    review_id TEXT NOT NULL,

    order_id TEXT NOT NULL
        REFERENCES orders(order_id),

    review_score INTEGER
        CHECK (review_score BETWEEN 1 AND 5),

    review_comment_title TEXT,
    review_comment_message TEXT,
    review_creation_date TIMESTAMP,
    review_answer_timestamp TIMESTAMP
);

CREATE TABLE IF NOT EXISTS geolocation (
    id BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    geolocation_zip_code_prefix VARCHAR(5),
    geolocation_lat DOUBLE PRECISION,
    geolocation_lng DOUBLE PRECISION,
    geolocation_city TEXT,
    geolocation_state TEXT
);

CREATE INDEX IF NOT EXISTS idx_customer_unique
ON customers(customer_unique_id);

CREATE INDEX IF NOT EXISTS idx_orders_customer
ON orders(customer_id);

CREATE INDEX IF NOT EXISTS idx_orders_purchase_date
ON orders(order_purchase_timestamp);

CREATE INDEX IF NOT EXISTS idx_orders_status
ON orders(order_status);

CREATE INDEX IF NOT EXISTS idx_order_items_product
ON order_items(product_id);

CREATE INDEX IF NOT EXISTS idx_order_items_seller
ON order_items(seller_id);

CREATE INDEX IF NOT EXISTS idx_reviews_order
ON reviews(order_id);

CREATE INDEX IF NOT EXISTS idx_reviews_original_id
ON reviews(review_id);

CREATE INDEX IF NOT EXISTS idx_products_category
ON products(product_category_name);

CREATE INDEX IF NOT EXISTS idx_geolocation_zip
ON geolocation(geolocation_zip_code_prefix);

COMMIT;