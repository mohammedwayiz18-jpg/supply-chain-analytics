
"""
Real-Time Supply Chain Intelligence System
FastAPI REST API Backend
Version 2.0
"""

import logging
from api.prediction import router as prediction_router
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException
from sqlalchemy import text

from api.database import engine

from api.schemas import (
    OrderEvent,
    EventResponse,
    HealthResponse
)

from config.settings import (
    APP_NAME,
    APP_VERSION
)

from realtime.event_processor import (
    process_order_event
)


logger = logging.getLogger(__name__)


app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description=(
        "Real-time supply chain transaction "
        "ingestion, cloud database integration "
        "and operational intelligence API."
    ),
    docs_url="/docs",
    redoc_url="/redoc"
)
app.include_router(prediction_router)

@app.get("/", tags=["System"])
def root():

    return {
        "application": APP_NAME,
        "version": APP_VERSION,
        "status": "Running",
        "mode": "Synthetic transaction simulation",
        "documentation": "/docs",
        "health_check": "/health"
    }


@app.get(
    "/health",
    response_model=HealthResponse,
    tags=["System"]
)
def health_check():

    try:

        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "application": APP_NAME,
            "version": APP_VERSION,
            "database": "connected",
            "timestamp": datetime.now(timezone.utc)
        }

    except Exception:

        raise HTTPException(
            status_code=503,
            detail="Cloud database unavailable."
        )


@app.post(
    "/api/v1/events/orders",
    response_model=EventResponse,
    tags=["Order Events"]
)
def receive_order_event(event: OrderEvent):

    try:

        return process_order_event(event)

    except Exception as error:

        logger.error(
            "Transaction failed: %s",
            type(error).__name__
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to process order event."
        )


@app.get(
    "/api/v1/orders",
    tags=["Orders"]
)
def get_recent_orders():

    try:

        with engine.connect() as connection:

            result = connection.execute(
                text("""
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
                    LIMIT 20
                """)
            )

            orders = [
                dict(row)
                for row in result.mappings()
            ]

        return {
            "count": len(orders),
            "orders": orders
        }

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve orders."
        )


@app.get(
    "/api/v1/analytics/kpis",
    tags=["Analytics"]
)
def get_live_kpis():

    try:

        with engine.connect() as connection:

            result = connection.execute(
                text("""
                    SELECT
                        COUNT(*) AS total_orders,
                        COUNT(DISTINCT customer_id)
                            AS total_customers,
                        COALESCE(SUM(quantity), 0)
                            AS total_units,
                        COALESCE(SUM(revenue), 0)
                            AS total_revenue,
                        COALESCE(SUM(profit), 0)
                            AS total_profit,
                        COALESCE(
                            ROUND(
                                SUM(profit) * 100.0 /
                                NULLIF(SUM(revenue), 0),
                                2
                            ),
                            0
                        ) AS profit_margin,
                        COALESCE(
                            ROUND(
                                SUM(revenue) /
                                NULLIF(COUNT(*), 0),
                                2
                            ),
                            0
                        ) AS average_order_value
                    FROM realtime.live_orders
                    WHERE order_status <> 'Cancelled'
                """)
            )

            kpis = dict(
                result.mappings().one()
            )

        return {
            "status": "success",
            "timestamp": datetime.now(timezone.utc),
            "kpis": kpis
        }

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Unable to calculate live KPIs."
        )
