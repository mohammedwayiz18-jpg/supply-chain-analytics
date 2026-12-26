import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = ROOT / "data/processed/cleaned_supply_chain.csv"

REPORT_PATH = ROOT / "reports/data_validation_report.csv"


def validate_data():

    print("Starting data validation...")

    df = pd.read_csv(DATA_PATH, low_memory=False)

    print("\n--- DATASET OVERVIEW ---")
    print("Total Rows:", df.shape[0])
    print("Total Columns:", df.shape[1])

    print("\n--- DUPLICATE ANALYSIS ---")
    print("Duplicate Rows:", df.duplicated().sum())

    print("\n--- MISSING VALUE ANALYSIS ---")

    missing_report = pd.DataFrame({
        "column_name": df.columns,
        "data_type": df.dtypes.astype(str).values,
        "missing_count": df.isnull().sum().values,
        "missing_percentage": (
            df.isnull().mean() * 100
        ).round(2).values,
        "unique_values": df.nunique().values
    })

    missing_report = missing_report.sort_values(
        "missing_percentage",
        ascending=False
    )

    print(
        missing_report[
            missing_report["missing_count"] > 0
        ].to_string(index=False)
    )

    print("\n--- NUMERICAL VALIDATION ---")

    columns_to_check = [
        "sales",
        "product_price",
        "order_item_quantity",
        "days_for_shipping_real",
        "days_for_shipment_scheduled"
    ]

    for column in columns_to_check:
        if column in df.columns:
            values = pd.to_numeric(
                df[column], errors="coerce"
            )

            print(
                f"{column}: "
                f"Negative values = {(values < 0).sum()}"
            )

    print("\n--- ORDER ITEM VALIDATION ---")

    if "order_item_id" in df.columns:
        print(
            "Duplicate Order Item IDs:",
            df["order_item_id"].duplicated().sum()
        )

    REPORT_PATH.parent.mkdir(
        parents=True, exist_ok=True
    )

    missing_report.to_csv(REPORT_PATH, index=False)

    print("\nData validation completed successfully!")
    print("Report saved at:", REPORT_PATH)


if __name__ == "__main__":
    validate_data()