
"""
Centralized configuration for the Real-Time
Supply Chain Intelligence System.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

REALTIME_DATABASE_URL = os.getenv("REALTIME_DATABASE_URL")

if not REALTIME_DATABASE_URL:
    raise RuntimeError(
        "REALTIME_DATABASE_URL is missing from the .env file."
    )

APP_NAME = "Real-Time Supply Chain Intelligence System"
APP_VERSION = "2.0.0"

EVENT_INTERVAL_SECONDS = 5
DASHBOARD_REFRESH_SECONDS = 10

TARGET_SERVICE_LEVEL = 0.95
LOW_STOCK_THRESHOLD = 20
