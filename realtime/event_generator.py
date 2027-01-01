
"""
Real-Time Supply Chain Intelligence System
Synthetic Order Event Generator
"""

import json
import random
import time

from uuid import uuid4
from datetime import datetime, timezone
from decimal import Decimal

from faker import Faker


fake = Faker()

EVENT_INTERVAL_SECONDS = 5

PRODUCTS = [
    {
        "product_id": "P001",
        "product_name": "Wireless Headphones",
        "category": "Electronics",
        "unit_price": 120.00,
        "unit_cost": 75.00
    },
    {
        "product_id": "P002",
        "product_name": "Laptop Backpack",
        "category": "Accessories",
        "unit_price": 65.00,
        "unit_cost": 35.00
    },
    {
        "product_id": "P003",
        "product_name": "Running Shoes",
        "category": "Sports",
        "unit_price": 95.00,
        "unit_cost": 55.00
    },
    {
        "product_id": "P004",
        "product_name": "Office Chair",
        "category": "Furniture",
        "unit_price": 250.00,
        "unit_cost": 170.00
    },
    {
        "product_id": "P005",
        "product_name": "Smart Watch",
        "category": "Electronics",
        "unit_price": 180.00,
        "unit_cost": 110.00
    },
    {
        "product_id": "P006",
        "product_name": "Yoga Mat",
        "category": "Sports",
        "unit_price": 35.00,
        "unit_cost": 18.00
    },
    {
        "product_id": "P007",
        "product_name": "Bluetooth Speaker",
        "category": "Electronics",
        "unit_price": 85.00,
        "unit_cost": 50.00
    },
    {
        "product_id": "P008",
        "product_name": "Study Desk",
        "category": "Furniture",
        "unit_price": 220.00,
        "unit_cost": 145.00
    }
]

LOCATIONS = [
    ("India", "South Asia"),
    ("United States", "North America"),
    ("United Kingdom", "Europe"),
    ("Germany", "Europe"),
    ("Singapore", "Southeast Asia"),
    ("Australia", "Oceania"),
    ("Japan", "East Asia"),
    ("Canada", "North America")
]

SHIPPING_MODES = [
    "Standard Class",
    "Second Class",
    "First Class",
    "Same Day"
]


def generate_order_event():
    """Generate one synthetic customer order."""

    product = random.choice(PRODUCTS)
    country, region = random.choice(LOCATIONS)

    quantity = random.randint(1, 5)

    shipping_mode = random.choices(
        SHIPPING_MODES,
        weights=[50, 25, 15, 10],
        k=1
    )[0]

    timestamp = datetime.now(
        timezone.utc
    ).isoformat()

    order_id = str(uuid4())

    order = {
        "order_id": order_id,
        "customer_id": (
            f"C{fake.random_int(min=1, max=5000):05d}"
        ),
        "product_id": product["product_id"],
        "product_name": product["product_name"],
        "category": product["category"],
        "quantity": quantity,
        "unit_price": product["unit_price"],
        "unit_cost": product["unit_cost"],
        "country": country,
        "region": region,
        "shipping_mode": shipping_mode,
        "order_status": "Pending",
        "order_timestamp": timestamp
    }

    event = {
        "event_id": str(uuid4()),
        "event_type": "ORDER_CREATED",
        "entity_id": order_id,
        "event_timestamp": timestamp,
        "event_data": order
    }

    return event


def display_event(event):
    """Display a readable order summary."""

    order = event["event_data"]

    price = Decimal(str(order["unit_price"]))
    cost = Decimal(str(order["unit_cost"]))

    revenue = price * order["quantity"]
    profit = (price - cost) * order["quantity"]

    print("-" * 65)
    print("NEW ORDER EVENT RECEIVED")
    print("-" * 65)

    print(f"Event ID     : {event['event_id']}")
    print(f"Order ID     : {order['order_id']}")
    print(f"Customer     : {order['customer_id']}")
    print(f"Product      : {order['product_name']}")
    print(f"Category     : {order['category']}")
    print(f"Quantity     : {order['quantity']}")
    print(f"Revenue      : ${revenue:,.2f}")
    print(f"Gross Profit : ${profit:,.2f}")
    print(f"Country      : {order['country']}")
    print(f"Region       : {order['region']}")
    print(f"Shipping     : {order['shipping_mode']}")
    print(f"Status       : {order['order_status']}")
    print(f"Timestamp    : {event['event_timestamp']}")

    print("-" * 65)


def run_generator():
    """Continuously generate simulated orders."""

    print("=" * 65)
    print("REAL-TIME SUPPLY CHAIN EVENT GENERATOR")
    print("=" * 65)
    print("Mode: Synthetic transaction simulation")
    print(f"Interval: {EVENT_INTERVAL_SECONDS} seconds")
    print("Press Ctrl+C to stop.")
    print("=" * 65)

    total_events = 0

    try:
        while True:

            event = generate_order_event()

            display_event(event)

            total_events += 1

            print(f"Total events generated: {total_events}")
            print()

            time.sleep(EVENT_INTERVAL_SECONDS)

    except KeyboardInterrupt:

        print("\n" + "=" * 65)
        print("EVENT GENERATOR STOPPED")
        print(f"Total events generated: {total_events}")
        print("=" * 65)


if __name__ == "__main__":
    run_generator()
