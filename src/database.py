import os
import pandas as pd

from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

# Project root directory
ROOT = Path(__file__).resolve().parents[1]

# Load database credentials
load_dotenv(ROOT / ".env")

# Processed dataset path
DATA_PATH = ROOT / "data/processed/final_supply_chain.csv"


def get_engine():

    database_url = URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME")
    )

    return create_engine(database_url)


def load_data():

    print("Connecting to PostgreSQL...")

    engine = get_engine()

    # Test database connection
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    print("Database connected successfully!")

    # Load processed CSV
    print("Reading dataset...")

    df = pd.read_csv(DATA_PATH, low_memory=False)

    print("Dataset shape:", df.shape)

    # Convert date columns
    date_columns = [
        "order_date_dateorders",
        "shipping_date_dateorders"
    ]

    for column in date_columns:
        if column in df.columns:
            df[column] = pd.to_datetime(
                df[column],
                errors="coerce"
            )

    # Upload dataset
    print("Uploading data to PostgreSQL...")

    with engine.begin() as connection:

        df.to_sql(
            name="supply_chain",
            con=connection,
            if_exists="fail",
            index=False,
            chunksize=1000
        )

        row_count = connection.execute(
            text("SELECT COUNT(*) FROM supply_chain")
        ).scalar()

        if row_count != len(df):
            raise ValueError("Row count mismatch!")

    print("Data uploaded successfully!")
    print("Database: supply_chain_db")
    print("Table: supply_chain")
    print("CSV Rows:", len(df))
    print("Database Rows:", row_count)

    engine.dispose()


if __name__ == "__main__":
    load_data()