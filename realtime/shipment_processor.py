
"""
REAL-TIME SUPPLY CHAIN INTELLIGENCE SYSTEM
Automated Shipment Risk Processing
Version 2.0
"""

import time
import logging
from uuid import uuid4
from datetime import timedelta

from sqlalchemy import text

from api.database import engine
from ml.predict_delivery import (
    predict_delivery_risk,
    load_model
)


# =====================================================
# LOGGING CONFIGURATION
# =====================================================

logging.basicConfig(
    level=logging.INFO,
    format=(
        "%(asctime)s | %(levelname)s | %(message)s"
    )
)

logger = logging.getLogger(__name__)


# =====================================================
# SHIPMENT CONFIGURATION
# =====================================================

PROCESS_INTERVAL = 10
BATCH_SIZE = 50

SHIPPING_DAYS = {
    "Same Day": 0,
    "First Class": 1,
    "Second Class": 2,
    "Standard Class": 4
}

HIGH_RISK_THRESHOLD = 0.70

# Synthetic categories may differ from the
# historical DataCo training categories.
#
# Add mappings only after verifying that the
# categories are semantically equivalent.

CATEGORY_MAPPING = {}


# =====================================================
# GET UNPROCESSED ORDERS
# =====================================================

def get_pending_orders():

    query = text("""
        SELECT
            o.order_id,
            o.product_name,
            o.category,
            o.quantity,
            o.shipping_mode,
            o.order_timestamp
        FROM realtime.live_orders o
        LEFT JOIN realtime.live_shipments s
            ON o.order_id = s.order_id
        WHERE s.shipment_id IS NULL
          AND o.order_status IN (
              'Pending',
              'Processing'
          )
        ORDER BY o.order_timestamp
        LIMIT :batch_size
    """)

    with engine.connect() as connection:

        rows = connection.execute(
            query,
            {"batch_size": BATCH_SIZE}
        ).mappings().all()

        return [dict(row) for row in rows]


# =====================================================
# PREDICT SHIPMENT RISK
# =====================================================

def calculate_shipment_risk(order):

    category = CATEGORY_MAPPING.get(
        order["category"],
        order["category"]
    )

    prediction = predict_delivery_risk(
        shipping_mode=order["shipping_mode"],
        category_name=category,
        order_item_quantity=int(
            order["quantity"]
        )
    )

    # Do not assign unsupported predictions
    # to categories absent from training.

    if prediction["input_warnings"]:

        logger.warning(
            "Unsupported model inputs for order %s: %s",
            order["order_id"],
            prediction["input_warnings"]
        )

        return None

    return prediction


# =====================================================
# STORE SHIPMENT AND BUSINESS ALERT
# =====================================================

def process_shipment(order):

    prediction = calculate_shipment_risk(
        order
    )

    risk_score = None

    if prediction is not None:

        risk_score = prediction[
            "late_delivery_probability"
        ]

    shipping_days = SHIPPING_DAYS[
        order["shipping_mode"]
    ]

    scheduled_delivery = (
        order["order_timestamp"]
        + timedelta(days=shipping_days)
    )

    shipment_id = uuid4()

    with engine.begin() as connection:

        # Lock order to prevent concurrent changes.

        status = connection.execute(
            text("""
                SELECT order_status
                FROM realtime.live_orders
                WHERE order_id = :order_id
                FOR UPDATE
            """),
            {
                "order_id": order["order_id"]
            }
        ).scalar_one_or_none()

        if status not in (
            "Pending",
            "Processing"
        ):

            return "skipped"

        # Insert shipment only once per order.

        inserted = connection.execute(
            text("""
                INSERT INTO realtime.live_shipments (
                    shipment_id,
                    order_id,
                    shipping_mode,
                    shipment_status,
                    scheduled_delivery,
                    delivery_risk_score
                )
                VALUES (
                    :shipment_id,
                    :order_id,
                    :shipping_mode,
                    'Pending',
                    :scheduled_delivery,
                    :delivery_risk_score
                )
                ON CONFLICT (order_id)
                DO NOTHING
                RETURNING shipment_id
            """),
            {
                "shipment_id": shipment_id,
                "order_id": order["order_id"],
                "shipping_mode":
                    order["shipping_mode"],
                "scheduled_delivery":
                    scheduled_delivery,
                "delivery_risk_score":
                    risk_score
            }
        ).scalar_one_or_none()

        if inserted is None:

            return "duplicate"

        # Update order fulfillment status.

        connection.execute(
            text("""
                UPDATE realtime.live_orders
                SET order_status = 'Processing'
                WHERE order_id = :order_id
                  AND order_status = 'Pending'
            """),
            {
                "order_id": order["order_id"]
            }
        )

        # Generate alerts for high-risk shipments.

        if (
            risk_score is not None
            and risk_score >= HIGH_RISK_THRESHOLD
        ):

            alert_message = (
                f"High delivery risk detected for "
                f"{order['product_name']}. "
                f"Estimated late delivery risk: "
                f"{risk_score * 100:.2f}%. "
                f"Shipping mode: "
                f"{order['shipping_mode']}. "
                f"Shipment review recommended."
            )

            connection.execute(
                text("""
                    INSERT INTO realtime.business_alerts (
                        alert_type,
                        severity,
                        alert_message,
                        entity_id,
                        is_resolved
                    )
                    VALUES (
                        'DELIVERY_RISK',
                        'High',
                        :alert_message,
                        :entity_id,
                        FALSE
                    )
                """),
                {
                    "alert_message": alert_message,
                    "entity_id": str(shipment_id)
                }
            )

    if risk_score is None:

        logger.info(
            "Shipment created without prediction | %s",
            order["order_id"]
        )

        return "unscored"

    logger.info(
        "Shipment processed | Order: %s | "
        "Risk: %.2f%% | Level: %s",
        order["order_id"],
        risk_score * 100,
        prediction["risk_level"]
    )

    return "success"


# =====================================================
# CONTINUOUS SHIPMENT PROCESSING
# =====================================================

def run_shipment_processor():

    print("=" * 70)
    print("REAL-TIME SHIPMENT RISK PROCESSOR")
    print("=" * 70)

    # Verify model availability before starting.

    _, metadata = load_model()

    print(
        f"Model: {metadata['model_name']}"
    )

    print(
        f"Model version: {metadata['model_version']}"
    )

    print(
        f"Processing interval: "
        f"{PROCESS_INTERVAL} seconds"
    )

    counters = {
        "success": 0,
        "unscored": 0,
        "duplicate": 0,
        "skipped": 0,
        "failed": 0
    }

    try:

        while True:

            try:

                orders = get_pending_orders()

                if not orders:

                    logger.info(
                        "Waiting for new orders..."
                    )

                for order in orders:

                    try:

                        result = process_shipment(
                            order
                        )

                        counters[result] += 1

                    except Exception as error:

                        counters["failed"] += 1

                        logger.error(
                            "Shipment processing failed "
                            "for order %s: %s",
                            order["order_id"],
                            type(error).__name__
                        )

            except Exception as error:

                logger.error(
                    "Database polling failed: %s",
                    type(error).__name__
                )

            time.sleep(PROCESS_INTERVAL)

    except KeyboardInterrupt:

        print("\n" + "=" * 70)
        print("SHIPMENT PROCESSING SUMMARY")
        print("=" * 70)

        for name, value in counters.items():

            print(
                f"{name.capitalize()}: {value}"
            )

        print("Shipment processor stopped.")


if __name__ == "__main__":

    run_shipment_processor()
