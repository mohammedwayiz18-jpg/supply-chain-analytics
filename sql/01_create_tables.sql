-- Customer dimension

CREATE TABLE dim_customer AS
SELECT DISTINCT ON (customer_id)
    customer_id,
    customer_segment,
    customer_country,
    customer_state,
    customer_city
FROM supply_chain
WHERE customer_id IS NOT NULL
ORDER BY customer_id, order_date_dateorders DESC NULLS LAST;

ALTER TABLE dim_customer
ADD PRIMARY KEY (customer_id);


-- Product dimension

CREATE TABLE dim_product AS
SELECT DISTINCT ON (product_card_id)
    product_card_id AS product_id,
    product_name,
    category_name,
    product_price
FROM supply_chain
WHERE product_card_id IS NOT NULL
ORDER BY product_card_id, order_date_dateorders DESC NULLS LAST;

ALTER TABLE dim_product
ADD PRIMARY KEY (product_id);


-- Shipping dimension

CREATE TABLE dim_shipping (
    shipping_id SERIAL PRIMARY KEY,
    shipping_mode VARCHAR(100) UNIQUE NOT NULL
);

INSERT INTO dim_shipping (shipping_mode)
SELECT DISTINCT shipping_mode
FROM supply_chain
WHERE shipping_mode IS NOT NULL;


-- Date dimension

CREATE TABLE dim_date AS
SELECT DISTINCT
    order_date_dateorders::DATE AS date_id,
    order_year,
    order_month,
    order_month_name,
    order_quarter,
    order_day
FROM supply_chain
WHERE order_date_dateorders IS NOT NULL;

ALTER TABLE dim_date
ADD PRIMARY KEY (date_id);
-- Fact table

CREATE TABLE fact_orders AS
SELECT
    s.order_item_id,
    s.order_id,
    s.customer_id,
    s.product_card_id AS product_id,
    s.order_date_dateorders::DATE AS date_id,
    sh.shipping_id,
    s.order_item_quantity AS quantity,
    s.sales,
    s.sales_per_customer AS net_sales,
    s.benefit_per_order AS profit,
    s.profit_margin_pct,
    s.days_for_shipping_real,
    s.days_for_shipment_scheduled,
    s.delivery_delay_days,
    s.late_delivery_flag,
    s.delivery_status
FROM supply_chain s
LEFT JOIN dim_shipping sh
    ON s.shipping_mode = sh.shipping_mode;

ALTER TABLE fact_orders
ADD PRIMARY KEY (order_item_id);

ALTER TABLE fact_orders
ADD FOREIGN KEY (customer_id)
REFERENCES dim_customer(customer_id);

ALTER TABLE fact_orders
ADD FOREIGN KEY (product_id)
REFERENCES dim_product(product_id);

ALTER TABLE fact_orders
ADD FOREIGN KEY (date_id)
REFERENCES dim_date(date_id);

ALTER TABLE fact_orders
ADD FOREIGN KEY (shipping_id)
REFERENCES dim_shipping(shipping_id);
BEGIN;

CREATE TABLE fact_orders AS
SELECT
    s.order_item_id,
    s.order_id,
    s.customer_id,
    s.product_card_id AS product_id,
    s.order_date_dateorders::DATE AS date_id,
    sh.shipping_id,
    s.order_item_quantity AS quantity,
    s.sales,
    s.sales_per_customer AS net_sales,
    s.benefit_per_order AS profit,
    s.profit_margin_pct,
    s.days_for_shipping_real,
    s.days_for_shipment_scheduled,
    s.delivery_delay_days,
    s.late_delivery_flag,
    s.delivery_status
FROM supply_chain s
LEFT JOIN dim_shipping sh
    ON s.shipping_mode = sh.shipping_mode;

ALTER TABLE fact_orders
ADD PRIMARY KEY (order_item_id);

ALTER TABLE fact_orders
ADD FOREIGN KEY (customer_id)
REFERENCES dim_customer(customer_id);

ALTER TABLE fact_orders
ADD FOREIGN KEY (product_id)
REFERENCES dim_product(product_id);

ALTER TABLE fact_orders
ADD FOREIGN KEY (date_id)
REFERENCES dim_date(date_id);

ALTER TABLE fact_orders
ADD FOREIGN KEY (shipping_id)
REFERENCES dim_shipping(shipping_id);

COMMIT;