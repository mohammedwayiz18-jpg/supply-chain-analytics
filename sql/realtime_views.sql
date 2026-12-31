
-- =====================================================
-- REAL-TIME SUPPLY CHAIN INTELLIGENCE SYSTEM
-- Version 2.0 - Analytical Views
-- =====================================================

-- 1. Executive KPIs

CREATE OR REPLACE VIEW realtime.vw_live_kpis AS
SELECT
    COUNT(*) AS total_orders,
    COUNT(DISTINCT customer_id) AS total_customers,
    COALESCE(SUM(quantity), 0) AS total_units,
    COALESCE(SUM(revenue), 0) AS total_revenue,
    COALESCE(SUM(profit), 0) AS total_profit,
    COALESCE(
        ROUND(
            SUM(profit) * 100.0 /
            NULLIF(SUM(revenue), 0), 2
        ), 0
    ) AS profit_margin,
    COALESCE(
        ROUND(
            SUM(revenue) /
            NULLIF(COUNT(*), 0), 2
        ), 0
    ) AS average_order_value,
    MAX(order_timestamp) AS latest_order
FROM realtime.live_orders
WHERE order_status <> 'Cancelled';


-- 2. Minute-by-Minute Performance

CREATE OR REPLACE VIEW realtime.vw_live_minute_trends AS
SELECT
    DATE_TRUNC('minute', order_timestamp)
        AS time_bucket,
    COUNT(*) AS total_orders,
    SUM(quantity) AS total_units,
    SUM(revenue) AS total_revenue,
    SUM(profit) AS total_profit
FROM realtime.live_orders
WHERE order_status <> 'Cancelled'
GROUP BY 1;


-- 3. Product Performance

CREATE OR REPLACE VIEW realtime.vw_live_products AS
SELECT
    product_id,
    product_name,
    category,
    COUNT(*) AS total_orders,
    SUM(quantity) AS total_units,
    SUM(revenue) AS total_revenue,
    SUM(profit) AS total_profit,
    ROUND(
        SUM(profit) * 100.0 /
        NULLIF(SUM(revenue), 0), 2
    ) AS profit_margin
FROM realtime.live_orders
WHERE order_status <> 'Cancelled'
GROUP BY product_id, product_name, category;


-- 4. Category Performance

CREATE OR REPLACE VIEW realtime.vw_live_categories AS
SELECT
    category,
    COUNT(*) AS total_orders,
    SUM(quantity) AS total_units,
    SUM(revenue) AS total_revenue,
    SUM(profit) AS total_profit
FROM realtime.live_orders
WHERE order_status <> 'Cancelled'
GROUP BY category;


-- 5. Regional Performance

CREATE OR REPLACE VIEW realtime.vw_live_regions AS
SELECT
    region,
    country,
    COUNT(*) AS total_orders,
    COUNT(DISTINCT customer_id) AS total_customers,
    SUM(quantity) AS total_units,
    SUM(revenue) AS total_revenue,
    SUM(profit) AS total_profit
FROM realtime.live_orders
WHERE order_status <> 'Cancelled'
GROUP BY region, country;


-- 6. Shipping Mode Analysis

CREATE OR REPLACE VIEW realtime.vw_live_shipping AS
SELECT
    shipping_mode,
    COUNT(*) AS total_orders,
    SUM(quantity) AS total_units,
    SUM(revenue) AS total_revenue,
    SUM(profit) AS total_profit
FROM realtime.live_orders
WHERE order_status <> 'Cancelled'
GROUP BY shipping_mode;


-- 7. Event Processing Monitor

CREATE OR REPLACE VIEW realtime.vw_event_monitor AS
SELECT
    COUNT(*) AS total_events,
    COUNT(*) FILTER (
        WHERE processing_status = 'Processed'
    ) AS processed_events,
    COUNT(*) FILTER (
        WHERE processing_status = 'Pending'
    ) AS pending_events,
    COUNT(*) FILTER (
        WHERE processing_status = 'Failed'
    ) AS failed_events,
    COALESCE(
        ROUND(
            COUNT(*) FILTER (
                WHERE processing_status = 'Processed'
            ) * 100.0 / NULLIF(COUNT(*), 0), 2
        ), 0
    ) AS processing_success_rate
FROM realtime.transaction_events;


-- 8. Recent Transaction Feed

CREATE OR REPLACE VIEW realtime.vw_recent_transactions AS
SELECT
    order_id,
    customer_id,
    product_name,
    category,
    quantity,
    revenue,
    profit,
    country,
    region,
    shipping_mode,
    order_status,
    order_timestamp
FROM realtime.live_orders
ORDER BY order_timestamp DESC
LIMIT 50;

-- 9. Intelligent Inventory Monitoring

CREATE OR REPLACE VIEW realtime.vw_inventory_monitor AS
SELECT
    product_id,
    product_name,
    category,
    stock_quantity,
    safety_stock,
    reorder_point,
    lead_time_days,

    CASE
        WHEN stock_quantity = 0
            THEN 'Out of Stock'

        WHEN stock_quantity <= safety_stock
            THEN 'Critical'

        WHEN stock_quantity <= reorder_point
            THEN 'Low Stock'

        ELSE 'Healthy'
    END AS inventory_status,

    GREATEST(
        reorder_point - stock_quantity, 0
    ) AS stock_shortfall,

    CASE
        WHEN stock_quantity <= reorder_point
        THEN GREATEST(
            (reorder_point * 2) - stock_quantity, 0
        )
        ELSE 0
    END AS recommended_reorder_quantity,

    updated_at

FROM realtime.live_inventory;


-- 10. Executive Inventory KPIs

CREATE OR REPLACE VIEW realtime.vw_inventory_kpis AS
SELECT
    COUNT(*) AS total_products,

    COALESCE(
        SUM(stock_quantity), 0
    ) AS total_stock,

    COUNT(*) FILTER (
        WHERE inventory_status = 'Healthy'
    ) AS healthy_products,

    COUNT(*) FILTER (
        WHERE inventory_status = 'Low Stock'
    ) AS low_stock_products,

    COUNT(*) FILTER (
        WHERE inventory_status = 'Critical'
    ) AS critical_products,

    COUNT(*) FILTER (
        WHERE inventory_status = 'Out of Stock'
    ) AS out_of_stock_products,

    COALESCE(
        SUM(recommended_reorder_quantity), 0
    ) AS total_recommended_reorder

FROM realtime.vw_inventory_monitor;
