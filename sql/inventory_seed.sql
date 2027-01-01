
-- =====================================================
-- REAL-TIME SUPPLY CHAIN INTELLIGENCE SYSTEM
-- Initial Synthetic Inventory
-- =====================================================

INSERT INTO realtime.live_inventory (
    product_id,
    product_name,
    category,
    stock_quantity,
    safety_stock,
    reorder_point,
    lead_time_days
)
VALUES
    ('P001', 'Wireless Headphones',
     'Electronics', 250, 30, 60, 7),

    ('P002', 'Laptop Backpack',
     'Accessories', 180, 25, 50, 5),

    ('P003', 'Running Shoes',
     'Sports', 220, 30, 60, 7),

    ('P004', 'Office Chair',
     'Furniture', 100, 15, 30, 10),

    ('P005', 'Smart Watch',
     'Electronics', 150, 25, 50, 7),

    ('P006', 'Yoga Mat',
     'Sports', 300, 40, 80, 5),

    ('P007', 'Bluetooth Speaker',
     'Electronics', 200, 30, 60, 7),

    ('P008', 'Study Desk',
     'Furniture', 80, 10, 25, 10)

ON CONFLICT (product_id) DO NOTHING;
