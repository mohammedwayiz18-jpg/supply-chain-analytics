import pandas as pd
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

INPUT_PATH = ROOT / "data/processed/cleaned_supply_chain.csv"

OUTPUT_PATH = ROOT / "data/processed/final_supply_chain.csv"


def feature_engineering():

    print("Starting feature engineering...")

    df = pd.read_csv(INPUT_PATH, low_memory=False)

    print("Input dataset shape:", df.shape)

    # 1. Convert date columns

    date_columns = [
        "order_date_dateorders",
        "shipping_date_dateorders"
    ]

    for column in date_columns:

        df[column] = pd.to_datetime(
            df[column],
            format="mixed",
            errors="coerce"
        )

        print(
            f"{column}: "
            f"{df[column].isna().sum()} missing or invalid dates"
        )

    # 2. Extract date-related features

    df["order_year"] = df["order_date_dateorders"].dt.year

    df["order_month"] = df["order_date_dateorders"].dt.month

    df["order_month_name"] = (
        df["order_date_dateorders"].dt.month_name()
    )

    df["order_quarter"] = (
        df["order_date_dateorders"].dt.quarter
    )

    df["order_day"] = (
        df["order_date_dateorders"].dt.day_name()
    )

    df["year_month"] = (
        df["order_date_dateorders"]
        .dt.to_period("M")
        .astype("string")
    )

    # 3. Calculate delivery delay

    df["delivery_delay_days"] = (
        df["days_for_shipping_real"]
        - df["days_for_shipment_scheduled"]
    )

    # 4. Create delivery performance category

    df["delivery_performance"] = np.select(
        [
            df["delivery_delay_days"] > 0,
            df["delivery_delay_days"] == 0,
            df["delivery_delay_days"] < 0
        ],
        [
            "Late Delivery",
            "On Time",
            "Early Delivery"
        ],
        default="Unknown"
    )

    # 5. Create late delivery flag
    # Exclude cancelled shipments and unknown delays

    eligible = (
        df["delivery_delay_days"].notna()
        & df["delivery_status"].ne("Shipping canceled")
        & df["delivery_status"].notna()
    )

    df["late_delivery_flag"] = (
        (df["delivery_delay_days"] > 0)
        .astype("Int64")
        .where(eligible)
    )

    # 6. Calculate order item profit margin

    revenue = df["sales_per_customer"].replace(0, np.nan)

    df["profit_margin_pct"] = (
        df["benefit_per_order"] / revenue * 100
    ).round(2)

    # 7. Classify profitability

    df["profitability_status"] = np.select(
        [
            df["benefit_per_order"] > 0,
            df["benefit_per_order"] < 0,
            df["benefit_per_order"] == 0
        ],
        [
            "Profitable",
            "Loss Making",
            "Break Even"
        ],
        default="Unknown"
    )

    # 8. Calculate order-to-shipping duration

    df["order_to_shipping_days"] = (
        df["shipping_date_dateorders"]
        - df["order_date_dateorders"]
    ).dt.total_seconds() / 86400

    # 9. Save final analytical dataset

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(OUTPUT_PATH, index=False)

    print("\nFeature engineering completed!")

    print("Final dataset shape:", df.shape)

    print("\nDelivery Performance:")
    print(df["delivery_performance"].value_counts())

    print("\nProfitability Status:")
    print(df["profitability_status"].value_counts())

    print("\nFinal dataset saved at:")
    print(OUTPUT_PATH)

    return df


if __name__ == "__main__":
    feature_engineering()