CREATE OR REPLACE VIEW vw_executive_kpis AS
SELECT
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT customer_id) AS total_customers,
    SUM(quantity) AS total_units_sold,

    ROUND(SUM(net_sales)::NUMERIC, 2)
        AS total_revenue,

    ROUND(SUM(profit)::NUMERIC, 2)
        AS total_profit,

    ROUND(
        (SUM(profit) * 100.0 /
        NULLIF(SUM(net_sales), 0))::NUMERIC, 2
    ) AS profit_margin_pct,

    ROUND(
        (AVG(late_delivery_flag) * 100)::NUMERIC, 2
    ) AS late_delivery_rate_pct,

    ROUND(
        (SUM(net_sales) /
        NULLIF(COUNT(DISTINCT order_id), 0))::NUMERIC, 2
    ) AS average_order_value

FROM fact_orders;
CREATE OR REPLACE VIEW vw_monthly_performance AS
SELECT
    DATE_TRUNC('month', date_id)::DATE AS month,
    COUNT(DISTINCT order_id) AS total_orders,
    SUM(quantity) AS units_sold,
    ROUND(SUM(net_sales)::NUMERIC, 2) AS revenue,
    ROUND(SUM(profit)::NUMERIC, 2) AS profit,
    ROUND(
        (AVG(late_delivery_flag) * 100)::NUMERIC, 2
    ) AS late_delivery_rate_pct
FROM fact_orders
WHERE date_id IS NOT NULL
GROUP BY 1;
CREATE OR REPLACE VIEW vw_shipping_performance AS
SELECT
    s.shipping_mode,
    COUNT(*) AS total_order_items,
    COUNT(f.late_delivery_flag) AS eligible_items,
    SUM(f.late_delivery_flag) AS late_items,
    ROUND(
        (AVG(f.late_delivery_flag) * 100)::NUMERIC, 2
    ) AS late_delivery_rate_pct
FROM fact_orders f
JOIN dim_shipping s
    ON f.shipping_id = s.shipping_id
GROUP BY s.shipping_mode;
CREATE OR REPLACE VIEW vw_category_performance AS
SELECT
    p.category_name,
    SUM(f.quantity) AS units_sold,
    ROUND(SUM(f.net_sales)::NUMERIC, 2) AS revenue,
    ROUND(SUM(f.profit)::NUMERIC, 2) AS profit,
    ROUND(
        (SUM(f.profit) * 100.0 /
        NULLIF(SUM(f.net_sales), 0))::NUMERIC, 2
    ) AS profit_margin_pct
FROM fact_orders f
JOIN dim_product p
    ON f.product_id = p.product_id
GROUP BY p.category_name;
