
"""
Cloud PostgreSQL database connection module.
"""

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from config.settings import REALTIME_DATABASE_URL


engine = create_engine(
    REALTIME_DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=300,
    pool_size=5,
    max_overflow=5,
    connect_args={"connect_timeout": 15}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


def get_db():
    """Provide a database session."""
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


def test_connection():
    """Verify cloud database connectivity."""

    try:
        with engine.connect() as connection:
            result = connection.execute(
                text("SELECT current_database(), NOW();")
            )

            database_name, server_time = result.fetchone()

            print("=" * 55)
            print("CLOUD DATABASE CONNECTION SUCCESSFUL")
            print("=" * 55)
            print(f"Database: {database_name}")
            print(f"Server Time: {server_time}")
            print("Connection Status: ACTIVE")
            print("=" * 55)

            return True

    except Exception as error:
        print("Database connection failed.")
        print(f"Error type: {type(error).__name__}")
        return False


if __name__ == "__main__":
    raise SystemExit(0 if test_connection() else 1)
