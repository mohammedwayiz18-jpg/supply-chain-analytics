
"""
Real-Time Supply Chain Intelligence System
Continuous Transaction Streaming Pipeline
Version 2.0
"""

import time
import logging

import httpx

from realtime.event_generator import generate_order_event


API_BASE_URL = "http://127.0.0.1:8000"

ORDER_ENDPOINT = f"{API_BASE_URL}/api/v1/events/orders"
HEALTH_ENDPOINT = f"{API_BASE_URL}/health"

EVENT_INTERVAL = 5
MAX_RETRIES = 3
REQUEST_TIMEOUT = 30


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

logger = logging.getLogger(__name__)


def check_api_health(client):
    """Verify API and database availability."""

    try:
        response = client.get(HEALTH_ENDPOINT)
        response.raise_for_status()

        data = response.json()

        return (
            data.get("status") == "healthy"
            and data.get("database") == "connected"
        )

    except (httpx.HTTPError, ValueError):
        return False


def send_event(client, event):
    """Send an event with bounded retry handling."""

    for attempt in range(1, MAX_RETRIES + 1):

        try:

            response = client.post(
                ORDER_ENDPOINT,
                json=event
            )

            response.raise_for_status()

            result = response.json()

            status = result.get("status")

            if status in ("success", "duplicate"):
                return status

            return "failed"

        except httpx.HTTPStatusError as error:

            status_code = error.response.status_code

            logger.warning(
                "Attempt %s failed | HTTP %s",
                attempt,
                status_code
            )

            if status_code < 500 and status_code != 429:
                return "failed"

        except (httpx.RequestError, ValueError) as error:

            logger.warning(
                "Attempt %s failed | %s",
                attempt,
                type(error).__name__
            )

        if attempt < MAX_RETRIES:

            delay = 2 ** attempt

            logger.info(
                "Retrying in %s seconds...",
                delay
            )

            time.sleep(delay)

    return "failed"


def run_pipeline():

    generated = 0
    processed = 0
    duplicates = 0
    failed = 0

    started_at = time.monotonic()

    print("=" * 70)
    print("REAL-TIME SUPPLY CHAIN STREAMING PIPELINE")
    print("=" * 70)
    print("Version: 2.0.0")
    print("Mode: Synthetic live transactions")
    print(f"API: {API_BASE_URL}")
    print(f"Event interval: {EVENT_INTERVAL} seconds")
    print("Press Ctrl+C to stop.")
    print("=" * 70)

    with httpx.Client(
        timeout=REQUEST_TIMEOUT
    ) as client:

        if not check_api_health(client):

            logger.error(
                "API or database is unavailable."
            )

            logger.error(
                "Start the FastAPI server first."
            )

            return

        logger.info(
            "API and cloud database are connected."
        )

        try:

            while True:

                event = generate_order_event()

                generated += 1

                order = event["event_data"]

                logger.info(
                    "New order | Product: %s | Quantity: %s",
                    order["product_name"],
                    order["quantity"]
                )

                status = send_event(client, event)

                if status == "success":

                    processed += 1

                    logger.info(
                        "SUCCESS | Order stored in Neon"
                    )

                elif status == "duplicate":

                    duplicates += 1

                    logger.info(
                        "DUPLICATE | Event already stored"
                    )

                else:

                    failed += 1

                    logger.error(
                        "FAILED | Event not acknowledged"
                    )

                print("-" * 70)

                print(
                    f"Generated: {generated} | "
                    f"Processed: {processed} | "
                    f"Duplicates: {duplicates} | "
                    f"Failed: {failed}"
                )

                print("-" * 70)

                time.sleep(EVENT_INTERVAL)

        except KeyboardInterrupt:

            elapsed = time.monotonic() - started_at

            print("\n" + "=" * 70)
            print("STREAMING PIPELINE STOPPED")
            print("=" * 70)

            print(f"Generated events : {generated}")
            print(f"Processed events : {processed}")
            print(f"Duplicate events : {duplicates}")
            print(f"Failed events    : {failed}")
            print(f"Runtime          : {elapsed:.2f} seconds")

            print("=" * 70)


if __name__ == "__main__":
    run_pipeline()
