
-- =====================================================
-- PREDICTIVE SHIPMENT INTELLIGENCE
-- Supply Chain Control Tower v2.0
-- =====================================================

BEGIN;

-- 1. Shipment Risk Monitoring

CREATE OR REPLACE VIEW realtime.vw_shipment_risk AS

SELECT
    s.shipment_id,
    s.order_id,
    o.product_name,
    o.category,
    o.country,
    o.region,
    s.shipping_mode,
    s.shipment_status,
    s.scheduled_delivery,
    s.actual_delivery,
    s.delivery_risk_score,

    ROUND(
        s.delivery_risk_score * 100,
        2
    ) AS risk_percentage,

    CASE

        WHEN s.delivery_risk_score IS NULL
            THEN 'Unscored'

        WHEN s.delivery_risk_score >= 0.70
            THEN 'High'

        WHEN s.delivery_risk_score >= 0.40
            THEN 'Medium'

        ELSE 'Low'

    END AS risk_level,

    s.created_at,
    s.updated_at

FROM realtime.live_shipments s

JOIN realtime.live_orders o
    ON s.order_id = o.order_id

WHERE o.order_status <> 'Cancelled'
  AND s.shipment_status <> 'Cancelled';


-- 2. Executive Shipment Risk KPIs

CREATE OR REPLACE VIEW realtime.vw_shipment_risk_kpis AS

SELECT

    COUNT(*) AS total_shipments,

    COUNT(delivery_risk_score)
        AS predicted_shipments,

    COUNT(*) FILTER (
        WHERE risk_level = 'Unscored'
    ) AS unscored_shipments,

    COUNT(*) FILTER (
        WHERE risk_level = 'High'
    ) AS high_risk_shipments,

    COUNT(*) FILTER (
        WHERE risk_level = 'Medium'
    ) AS medium_risk_shipments,

    COUNT(*) FILTER (
        WHERE risk_level = 'Low'
    ) AS low_risk_shipments,

    ROUND(
        AVG(delivery_risk_score) * 100,
        2
    ) AS average_risk_percentage,

    COALESCE(
        ROUND(
            100.0 * COUNT(delivery_risk_score)
            / NULLIF(COUNT(*), 0),
            2
        ),
        0
    ) AS prediction_coverage,

    COALESCE(
        ROUND(
            100.0 * COUNT(*) FILTER (
                WHERE risk_level = 'High'
            )
            / NULLIF(
                COUNT(delivery_risk_score),
                0
            ),
            2
        ),
        0
    ) AS high_risk_rate

FROM realtime.vw_shipment_risk;


-- 3. Shipping Mode Risk Analytics

CREATE OR REPLACE VIEW realtime.vw_shipping_risk AS

SELECT

    shipping_mode,

    COUNT(*) AS total_shipments,

    COUNT(delivery_risk_score)
        AS predicted_shipments,

    COUNT(*) FILTER (
        WHERE risk_level = 'High'
    ) AS high_risk_shipments,

    COUNT(*) FILTER (
        WHERE risk_level = 'Unscored'
    ) AS unscored_shipments,

    ROUND(
        AVG(delivery_risk_score) * 100,
        2
    ) AS average_risk_percentage

FROM realtime.vw_shipment_risk

GROUP BY shipping_mode;


-- 4. Regional Delivery Risk Analytics

CREATE OR REPLACE VIEW realtime.vw_regional_risk AS

SELECT

    region,
    country,

    COUNT(*) AS total_shipments,

    COUNT(delivery_risk_score)
        AS predicted_shipments,

    COUNT(*) FILTER (
        WHERE risk_level = 'High'
    ) AS high_risk_shipments,

    ROUND(
        AVG(delivery_risk_score) * 100,
        2
    ) AS average_risk_percentage

FROM realtime.vw_shipment_risk

GROUP BY region, country;


-- 5. High-Risk Shipment Register

CREATE OR REPLACE VIEW realtime.vw_high_risk_shipments AS

SELECT *

FROM realtime.vw_shipment_risk

WHERE risk_level = 'High'
  AND shipment_status <> 'Delivered';


-- 6. Shipment Processing Indexes

CREATE INDEX IF NOT EXISTS idx_shipments_risk_score
ON realtime.live_shipments (
    delivery_risk_score
);

CREATE INDEX IF NOT EXISTS idx_shipments_scheduled_delivery
ON realtime.live_shipments (
    scheduled_delivery
);

COMMIT;
