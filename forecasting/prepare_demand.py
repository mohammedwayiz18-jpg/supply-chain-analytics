import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR / "data" / "raw"
    / "DataCoSupplyChainDataset.csv"
)

OUTPUT_DIR = BASE_DIR / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def prepare_demand():

    print("Loading historical dataset...")

    df = pd.read_csv(
        INPUT_FILE,
        encoding="latin1",
        low_memory=False
    )

    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(r"[^a-z0-9]+", "_", regex=True)
        .str.strip("_")
    )

    print("Original records:", len(df))

    required = [
        "order_date_dateorders",
        "product_card_id",
        "product_name",
        "category_name",
        "order_item_quantity",
        "order_status"
    ]

    missing = [
        col for col in required
        if col not in df.columns
    ]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    df = df[required].copy()

    df["order_date"] = pd.to_datetime(
        df["order_date_dateorders"],
        errors="coerce"
    ).dt.normalize()

    df["order_item_quantity"] = pd.to_numeric(
        df["order_item_quantity"],
        errors="coerce"
    )

    df = df.dropna(
        subset=[
            "order_date",
            "product_card_id",
            "product_name",
            "order_item_quantity"
        ]
    )

    df = df[
        ~df["order_status"].str.upper().str.strip().isin(
            ["CANCELED", "CANCELLED", "SUSPECTED_FRAUD"]
        )
    ]

    df = df[df["order_item_quantity"] > 0]

    if df.empty:
        raise ValueError("No valid demand records found.")

    daily_demand = (
        df.groupby(
            [
                "order_date",
                "product_card_id",
                "product_name",
                "category_name"
            ],
            as_index=False,
            dropna=False
        )
        .agg(
            daily_demand=("order_item_quantity", "sum")
        )
        .sort_values(["product_card_id", "order_date"])
    )

    daily_demand = daily_demand.rename(
        columns={"product_card_id": "product_id"}
    )

    output_file = OUTPUT_DIR / "daily_demand.csv"

    daily_demand.to_csv(
        output_file,
        index=False
    )

    print("\n===== DEMAND DATA SUMMARY =====")

    print("Valid records:", len(df))
    print("Daily demand records:", len(daily_demand))
    print("Unique products:", daily_demand["product_id"].nunique())
    print("Start date:", daily_demand["order_date"].min())
    print("End date:", daily_demand["order_date"].max())
    print("Total units:", daily_demand["daily_demand"].sum())

    print("\nTop 10 Products by Demand:")

    print(
        daily_demand.groupby("product_name")["daily_demand"]
        .sum()
        .nlargest(10)
    )

    print("\nDemand dataset created successfully!")
    print("Saved to:", output_file)


if __name__ == "__main__":
    prepare_demand()