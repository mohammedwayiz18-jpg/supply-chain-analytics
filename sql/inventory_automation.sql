
-- =====================================================
-- REAL-TIME SUPPLY CHAIN INTELLIGENCE SYSTEM
-- Automatic Inventory Processing and Business Alerts
-- Version 2.0
-- =====================================================

BEGIN;

CREATE OR REPLACE FUNCTION realtime.process_inventory()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    remaining_stock INTEGER;
    safety_level INTEGER;
    reorder_level INTEGER;
    alert_severity VARCHAR(20);
    alert_text TEXT;
BEGIN

    -- Ignore orders inserted as cancelled.
    IF NEW.order_status = 'Cancelled' THEN
        RETURN NEW;
    END IF;

    -- Atomically deduct available inventory.
    UPDATE realtime.live_inventory
    SET
        stock_quantity = stock_quantity - NEW.quantity,
        updated_at = NOW()
    WHERE product_id = NEW.product_id
      AND stock_quantity >= NEW.quantity
    RETURNING
        stock_quantity,
        safety_stock,
        reorder_point
    INTO
        remaining_stock,
        safety_level,
        reorder_level;

    -- Prevent overselling and unknown products.
    IF NOT FOUND THEN
        RAISE EXCEPTION
            'Insufficient inventory or unknown product: %',
            NEW.product_id;
    END IF;

    -- Determine inventory risk severity.
    IF remaining_stock = 0 THEN

        alert_severity := 'Critical';

        alert_text := FORMAT(
            '%s is out of stock.',
            NEW.product_name
        );

    ELSIF remaining_stock <= safety_level THEN

        alert_severity := 'High';

        alert_text := FORMAT(
            '%s has reached critical stock: %s units.',
            NEW.product_name,
            remaining_stock
        );

    ELSIF remaining_stock <= reorder_level THEN

        alert_severity := 'Medium';

        alert_text := FORMAT(
            '%s requires replenishment. Stock: %s units.',
            NEW.product_name,
            remaining_stock
        );

    ELSE

        RETURN NEW;

    END IF;

    -- Update an existing unresolved inventory alert.
    UPDATE realtime.business_alerts
    SET
        severity = alert_severity,
        alert_message = alert_text
    WHERE alert_type = 'INVENTORY'
      AND entity_id = NEW.product_id
      AND is_resolved = FALSE;

    -- Create an alert if one does not already exist.
    IF NOT FOUND THEN

        INSERT INTO realtime.business_alerts (
            alert_type,
            severity,
            alert_message,
            entity_id,
            is_resolved
        )
        VALUES (
            'INVENTORY',
            alert_severity,
            alert_text,
            NEW.product_id,
            FALSE
        );

    END IF;

    RETURN NEW;

END;
$$;


-- Activate automatic inventory processing.

DROP TRIGGER IF EXISTS trg_process_inventory
ON realtime.live_orders;

CREATE TRIGGER trg_process_inventory
AFTER INSERT ON realtime.live_orders
FOR EACH ROW
EXECUTE FUNCTION realtime.process_inventory();


-- Business alerts analytical view.

CREATE OR REPLACE VIEW realtime.vw_active_alerts AS
SELECT
    alert_id,
    alert_type,
    severity,
    alert_message,
    entity_id,
    created_at
FROM realtime.business_alerts
WHERE is_resolved = FALSE;


-- Executive alert KPIs.

CREATE OR REPLACE VIEW realtime.vw_alert_kpis AS
SELECT
    COUNT(*) AS total_active_alerts,

    COUNT(*) FILTER (
        WHERE severity = 'Critical'
    ) AS critical_alerts,

    COUNT(*) FILTER (
        WHERE severity = 'High'
    ) AS high_alerts,

    COUNT(*) FILTER (
        WHERE severity = 'Medium'
    ) AS medium_alerts,

    COUNT(*) FILTER (
        WHERE severity = 'Low'
    ) AS low_alerts

FROM realtime.business_alerts
WHERE is_resolved = FALSE;

COMMIT;
