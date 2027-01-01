
-- =====================================================
-- REAL-TIME SUPPLY CHAIN INTELLIGENCE SYSTEM
-- Version 2.0
-- Cloud PostgreSQL Database Schema
-- =====================================================

CREATE SCHEMA IF NOT EXISTS realtime;

-- 1. Live Orders

CREATE TABLE IF NOT EXISTS realtime.live_orders (
    order_id UUID PRIMARY KEY,
    customer_id VARCHAR(50) NOT NULL,
    product_id VARCHAR(50) NOT NULL,
    product_name VARCHAR(150) NOT NULL,
    category VARCHAR(100) NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price NUMERIC(12,2) NOT NULL CHECK (unit_price >= 0),
    unit_cost NUMERIC(12,2) NOT NULL CHECK (unit_cost >= 0),
    revenue NUMERIC(14,2)
        GENERATED ALWAYS AS (quantity * unit_price) STORED,
    profit NUMERIC(14,2)
        GENERATED ALWAYS AS (
            quantity * (unit_price - unit_cost)
        ) STORED,
    country VARCHAR(100),
    region VARCHAR(100),
    shipping_mode VARCHAR(50) NOT NULL,
    order_status VARCHAR(30) DEFAULT 'Pending'
        CHECK (order_status IN (
            'Pending', 'Processing', 'Shipped',
            'Delivered', 'Cancelled'
        )),
    order_timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 2. Live Inventory

CREATE TABLE IF NOT EXISTS realtime.live_inventory (
    product_id VARCHAR(50) PRIMARY KEY,
    product_name VARCHAR(150) NOT NULL,
    category VARCHAR(100) NOT NULL,
    stock_quantity INTEGER NOT NULL DEFAULT 0
        CHECK (stock_quantity >= 0),
    safety_stock INTEGER NOT NULL DEFAULT 0
        CHECK (safety_stock >= 0),
    reorder_point INTEGER NOT NULL DEFAULT 0
        CHECK (reorder_point >= 0),
    lead_time_days INTEGER NOT NULL DEFAULT 7
        CHECK (lead_time_days > 0),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 3. Live Shipments

CREATE TABLE IF NOT EXISTS realtime.live_shipments (
    shipment_id UUID PRIMARY KEY,
    order_id UUID NOT NULL UNIQUE
        REFERENCES realtime.live_orders(order_id),
    shipping_mode VARCHAR(50) NOT NULL,
    shipment_status VARCHAR(30) DEFAULT 'Pending'
        CHECK (shipment_status IN (
            'Pending', 'Dispatched', 'In Transit',
            'Delivered', 'Cancelled'
        )),
    scheduled_delivery TIMESTAMPTZ NOT NULL,
    actual_delivery TIMESTAMPTZ,
    delivery_risk_score NUMERIC(5,4)
        CHECK (delivery_risk_score BETWEEN 0 AND 1),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 4. Transaction Event Log

CREATE TABLE IF NOT EXISTS realtime.transaction_events (
    event_id UUID PRIMARY KEY,
    event_type VARCHAR(50) NOT NULL,
    entity_id VARCHAR(100) NOT NULL,
    event_data JSONB NOT NULL,
    processing_status VARCHAR(20) DEFAULT 'Pending'
        CHECK (processing_status IN (
            'Pending', 'Processed', 'Failed'
        )),
    event_timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    processed_at TIMESTAMPTZ
);

-- 5. Business Alerts

CREATE TABLE IF NOT EXISTS realtime.business_alerts (
    alert_id BIGSERIAL PRIMARY KEY,
    alert_type VARCHAR(50) NOT NULL,
    severity VARCHAR(20) NOT NULL
        CHECK (severity IN (
            'Low', 'Medium', 'High', 'Critical'
        )),
    alert_message TEXT NOT NULL,
    entity_id VARCHAR(100),
    is_resolved BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    resolved_at TIMESTAMPTZ
);

-- =====================================================
-- PERFORMANCE INDEXES
-- =====================================================

CREATE INDEX IF NOT EXISTS idx_live_orders_timestamp
ON realtime.live_orders(order_timestamp DESC);

CREATE INDEX IF NOT EXISTS idx_live_orders_product
ON realtime.live_orders(product_id);

CREATE INDEX IF NOT EXISTS idx_live_orders_status
ON realtime.live_orders(order_status);

CREATE INDEX IF NOT EXISTS idx_live_orders_region
ON realtime.live_orders(region);

CREATE INDEX IF NOT EXISTS idx_shipments_status
ON realtime.live_shipments(shipment_status);

CREATE INDEX IF NOT EXISTS idx_events_timestamp
ON realtime.transaction_events(event_timestamp DESC);

CREATE INDEX IF NOT EXISTS idx_events_status
ON realtime.transaction_events(processing_status);

CREATE INDEX IF NOT EXISTS idx_alerts_unresolved
ON realtime.business_alerts(created_at DESC)
WHERE is_resolved = FALSE;
