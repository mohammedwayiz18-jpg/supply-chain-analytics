
"""
Real-time transaction processing module.

Validates and stores incoming order events
in Neon Cloud PostgreSQL.
"""

import json
import logging

from sqlalchemy import text

from api.database import engine
from api.schemas import OrderEvent


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


def process_order_event(event: OrderEvent):

    order = event.event_data

    try:

        with engine.begin() as connection:

            # Register the incoming event.
            event_result = connection.execute(
                text("""
                    INSERT INTO realtime.transaction_events (
                        event_id,
                        event_type,
                        entity_id,
                        event_data,
                        processing_status,
                        event_timestamp
                    )
                    VALUES (
                        :event_id,
                        :event_type,
                        :entity_id,
                        CAST(:event_data AS JSONB),
                        'Pending',
                        :event_timestamp
                    )
                    ON CONFLICT (event_id)
                    DO NOTHING
                    RETURNING event_id
                """),
                {
                    "event_id": event.event_id,
                    "event_type": event.event_type,
                    "entity_id": str(event.entity_id),
                    "event_data": json.dumps(
                        order.model_dump(mode="json")
                    ),
                    "event_timestamp": event.event_timestamp
                }
            )

            if event_result.fetchone() is None:

                logger.info("Duplicate event ignored.")

                return {
                    "status": "duplicate",
                    "message": "Event already processed.",
                    "event_id": event.event_id,
                    "order_id": order.order_id
                }

            # Insert the customer order.
            order_result = connection.execute(
                text("""
                    INSERT INTO realtime.live_orders (
                        order_id,
                        customer_id,
                        product_id,
                        product_name,
                        category,
                        quantity,
                        unit_price,
                        unit_cost,
                        country,
                        region,
                        shipping_mode,
                        order_status,
                        order_timestamp
                    )
                    VALUES (
                        :order_id,
                        :customer_id,
                        :product_id,
                        :product_name,
                        :category,
                        :quantity,
                        :unit_price,
                        :unit_cost,
                        :country,
                        :region,
                        :shipping_mode,
                        :order_status,
                        :order_timestamp
                    )
                    ON CONFLICT (order_id)
                    DO NOTHING
                    RETURNING order_id
                """),
                order.model_dump()
            )

            order_inserted = (
                order_result.fetchone() is not None
            )

            # Mark the event as processed.
            connection.execute(
                text("""
                    UPDATE realtime.transaction_events
                    SET processing_status = 'Processed',
                        processed_at = NOW()
                    WHERE event_id = :event_id
                """),
                {"event_id": event.event_id}
            )

        if not order_inserted:

            logger.info("Duplicate order ignored.")

            return {
                "status": "duplicate",
                "message": "Order already exists.",
                "event_id": event.event_id,
                "order_id": order.order_id
            }

        logger.info(
            "Order processed successfully: %s",
            order.order_id
        )

        return {
            "status": "success",
            "message": "Order stored successfully.",
            "event_id": event.event_id,
            "order_id": order.order_id
        }

    except Exception as error:

        logger.error(
            "Order processing failed: %s",
            type(error).__name__
        )

        raise
