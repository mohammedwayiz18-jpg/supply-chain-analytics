
"""
Initialize the Real-Time Supply Chain
cloud PostgreSQL database.
"""

from pathlib import Path

from sqlalchemy import text

from api.database import engine


BASE_DIR = Path(__file__).resolve().parent.parent

SCHEMA_FILE = BASE_DIR / "sql" / "realtime_schema.sql"


def initialize_database():
    """Create and verify the real-time database tables."""

    print("=" * 60)
    print("REAL-TIME DATABASE INITIALIZATION")
    print("=" * 60)

    if not SCHEMA_FILE.exists():
        print("ERROR: SQL schema file not found.")
        return False

    try:
        sql_script = SCHEMA_FILE.read_text(
            encoding="utf-8"
        )

        print("Connecting to Neon PostgreSQL...")

        with engine.begin() as connection:

            print("Creating database schema and tables...")

            for statement in sql_script.split(";"):
                if statement.strip():
                    connection.exec_driver_sql(statement)

            result = connection.execute(
                text("""
                    SELECT table_name
                    FROM information_schema.tables
                    WHERE table_schema = 'realtime'
                      AND table_type = 'BASE TABLE'
                    ORDER BY table_name
                """)
            )

            tables = {row[0] for row in result}

            expected_tables = {
                "live_orders",
                "live_inventory",
                "live_shipments",
                "transaction_events",
                "business_alerts"
            }

            missing_tables = expected_tables - tables

            if missing_tables:
                raise RuntimeError(
                    "Required database tables are missing."
                )

        print("\nDATABASE TABLES VERIFIED")
        print("-" * 60)

        for table in sorted(tables):
            print(f"[OK] realtime.{table}")

        print("-" * 60)
        print(f"Total tables: {len(tables)}")
        print("DATABASE INITIALIZATION SUCCESSFUL")
        print("=" * 60)

        return True

    except Exception as error:
        print("\nDatabase initialization failed.")
        print(f"Error type: {type(error).__name__}")
        return False


if __name__ == "__main__":
    raise SystemExit(
        0 if initialize_database() else 1
    )
