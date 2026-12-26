SELECT
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT customer_id) AS total_customers,
    SUM(quantity) AS total_units_sold,
    ROUND(SUM(net_sales)::NUMERIC, 2) AS total_revenue,
    ROUND(SUM(profit)::NUMERIC, 2) AS total_profit,
    ROUND(
        (SUM(profit) * 100.0 /
        NULLIF(SUM(net_sales), 0))::NUMERIC, 2
    ) AS profit_margin_pct
FROM fact_orders;
SELECT
    s.shipping_mode,
    COUNT(*) AS total_order_items,
    COUNT(f.late_delivery_flag) AS eligible_items,
    SUM(f.late_delivery_flag) AS late_items,
    ROUND(
        (AVG(f.late_delivery_flag) * 100)::NUMERIC, 2
    ) AS late_delivery_rate_pct,
    ROUND(
        AVG(f.delivery_delay_days)::NUMERIC, 2
    ) AS avg_delay_days
FROM fact_orders f
JOIN dim_shipping s
    ON f.shipping_id = s.shipping_id
GROUP BY s.shipping_mode
ORDER BY late_delivery_rate_pct DESC NULLS LAST;
WITH monthly_revenue AS (
    SELECT
        DATE_TRUNC('month', date_id)::DATE AS month,
        SUM(net_sales) AS revenue,
        SUM(profit) AS profit
    FROM fact_orders
    WHERE date_id IS NOT NULL
    GROUP BY 1
),
growth AS (
    SELECT *,
        LAG(revenue) OVER (
            ORDER BY month
        ) AS previous_revenue
    FROM monthly_revenue
)
SELECT
    month,
    ROUND(revenue::NUMERIC, 2) AS revenue,
    ROUND(profit::NUMERIC, 2) AS profit,
    ROUND(
        ((revenue - previous_revenue) * 100.0 /
        NULLIF(previous_revenue, 0))::NUMERIC, 2
    ) AS monthly_growth_pct
FROM growth
ORDER BY month;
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
GROUP BY p.category_name
ORDER BY profit DESC;
SELECT
    c.customer_segment,
    COUNT(DISTINCT f.customer_id) AS total_customers,
    COUNT(DISTINCT f.order_id) AS total_orders,
    ROUND(SUM(f.net_sales)::NUMERIC, 2) AS revenue,
    ROUND(SUM(f.profit)::NUMERIC, 2) AS profit,
    ROUND(
        (SUM(f.net_sales) /
        NULLIF(COUNT(DISTINCT f.order_id), 0))::NUMERIC, 2
    ) AS average_order_value
FROM fact_orders f
JOIN dim_customer c
    ON f.customer_id = c.customer_id
GROUP BY c.customer_segment
ORDER BY revenue DESC;
SELECT
    p.product_id,
    p.product_name,
    p.category_name,
    SUM(f.quantity) AS units_sold,
    ROUND(SUM(f.net_sales)::NUMERIC, 2) AS revenue,
    ROUND(SUM(f.profit)::NUMERIC, 2) AS total_loss
FROM fact_orders f
JOIN dim_product p
    ON f.product_id = p.product_id
GROUP BY
    p.product_id,
    p.product_name,
    p.category_name
HAVING SUM(f.profit) < 0
ORDER BY total_loss ASC
LIMIT 10;
