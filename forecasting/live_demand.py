"""
REAL-TIME SUPPLY CHAIN INTELLIGENCE
Live Product Demand Analytics Engine
"""

import json

from pathlib import Path
from datetime import datetime, timezone

import pandas as pd
import numpy as np

from sqlalchemy import text
from api.database import engine


# ==========================================
# PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

REPORT_DIR = BASE_DIR / "reports" / "demand"

REPORT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

MIN_ACTIVE_DAYS = 7

LOOKBACK_DAYS = 28


# ==========================================
# LOAD LIVE ORDERS AND INVENTORY
# ==========================================

def load_data():

    order_query = """
        SELECT
            order_id,
            product_id,
            product_name,
            category,
            quantity,
            revenue,
            order_status,
            order_timestamp
        FROM realtime.live_orders
        WHERE LOWER(TRIM(order_status))
            NOT IN (
                'cancelled',
                'canceled',
                'suspected_fraud',
                'suspected fraud'
            )
        ORDER BY order_timestamp
    """

    inventory_query = """
        SELECT
            product_id,
            product_name,
            category,
            stock_quantity,
            safety_stock,
            reorder_point,
            lead_time_days,
            inventory_status
        FROM realtime.vw_inventory_monitor
        ORDER BY product_id
    """

    with engine.connect() as connection:

        orders = pd.read_sql(
            text(order_query),
            connection
        )

        inventory = pd.read_sql(
            text(inventory_query),
            connection
        )

    if orders.empty:

        raise ValueError(
            "No eligible live orders available."
        )

    if inventory.empty:

        raise ValueError(
            "No inventory records available."
        )

    return orders, inventory


# ==========================================
# DATA VALIDATION
# ==========================================

def validate_data(orders, inventory):

    orders["order_timestamp"] = pd.to_datetime(
        orders["order_timestamp"],
        utc=True,
        errors="raise"
    )

    orders["quantity"] = pd.to_numeric(
        orders["quantity"],
        errors="raise"
    )

    orders["revenue"] = pd.to_numeric(
        orders["revenue"],
        errors="raise"
    )

    inventory_columns = [
        "stock_quantity",
        "safety_stock",
        "reorder_point",
        "lead_time_days"
    ]

    for column in inventory_columns:

        inventory[column] = pd.to_numeric(
            inventory[column],
            errors="raise"
        )

        if (
            inventory[column].isna().any()
            or (inventory[column] < 0).any()
        ):

            raise ValueError(
                f"Invalid inventory values: {column}"
            )

    if orders[
        ["product_id", "quantity", "order_timestamp"]
    ].isna().any().any():

        raise ValueError(
            "Missing required order data."
        )

    if (orders["quantity"] <= 0).any():

        raise ValueError(
            "Invalid order quantities detected."
        )

    if inventory["product_id"].duplicated().any():

        raise ValueError(
            "Duplicate inventory product IDs detected."
        )

    missing_products = set(
        orders["product_id"]
    ) - set(
        inventory["product_id"]
    )

    if missing_products:

        raise ValueError(
            f"Missing inventory products: {missing_products}"
        )

    orders["order_date"] = (
        orders["order_timestamp"]
        .dt.normalize()
    )

    return orders, inventory


# ==========================================
# DAILY DEMAND ANALYSIS
# ==========================================

def calculate_daily_demand(orders):

    daily = (
        orders.groupby(
            ["order_date", "product_id"],
            as_index=False
        )
        .agg(
            daily_orders=(
                "order_id",
                "nunique"
            ),

            daily_units=(
                "quantity",
                "sum"
            ),

            daily_order_value=(
                "revenue",
                "sum"
            )
        )
    )

    return daily


# ==========================================
# PRODUCT DEMAND ANALYSIS
# ==========================================

def calculate_product_demand(
    orders,
    inventory,
    daily
):

    product = (
        orders.groupby(
            "product_id",
            as_index=False
        )
        .agg(

            total_orders=(
                "order_id",
                "nunique"
            ),

            total_units_ordered=(
                "quantity",
                "sum"
            ),

            total_order_value=(
                "revenue",
                "sum"
            ),

            average_order_quantity=(
                "quantity",
                "mean"
            ),

            first_order=(
                "order_timestamp",
                "min"
            ),

            last_order=(
                "order_timestamp",
                "max"
            )
        )
    )

    result = inventory.merge(
        product,
        on="product_id",
        how="left",
        validate="one_to_one"
    )

    fill_columns = [
        "total_orders",
        "total_units_ordered",
        "total_order_value",
        "average_order_quantity"
    ]

    result[fill_columns] = (
        result[fill_columns].fillna(0)
    )

    # Exclude today's incomplete UTC date
    # and the first observed date.

    today = pd.Timestamp.now(
        tz="UTC"
    ).normalize()

    first_day = daily["order_date"].min()

    start = max(
        first_day + pd.Timedelta(days=1),
        today - pd.Timedelta(days=LOOKBACK_DAYS)
    )

    recent = daily[
        (daily["order_date"] >= start)
        & (daily["order_date"] < today)
    ].copy()

    # Only use dates with observed simulator activity.

    active_dates = sorted(
        recent["order_date"].unique()
    )

    active_days = len(active_dates)

    result["observed_active_days"] = active_days

    if active_days > 0:

        demand_matrix = recent.pivot_table(
            index="order_date",
            columns="product_id",
            values="daily_units",
            aggfunc="sum",
            fill_value=0
        )

        demand_matrix = demand_matrix.reindex(
            index=active_dates,
            columns=inventory["product_id"].tolist(),
            fill_value=0
        )

        average = demand_matrix.mean()

        deviation = demand_matrix.std(ddof=1)

        result["average_daily_demand"] = (
            result["product_id"].map(average)
        )

        result["demand_std_dev"] = (
            result["product_id"].map(deviation)
        )

    else:

        result["average_daily_demand"] = np.nan

        result["demand_std_dev"] = np.nan

    result["demand_rank"] = (
        result["total_units_ordered"]
        .rank(
            ascending=False,
            method="dense"
        )
        .astype(int)
    )

    total_units = result[
        "total_units_ordered"
    ].sum()

    result["demand_share_pct"] = (
        result["total_units_ordered"]
        / total_units * 100
    ).round(2)

    result["demand_variability_pct"] = (

        result["demand_std_dev"]

        / result["average_daily_demand"].replace(
            0,
            np.nan
        )

        * 100

    ).round(2)

    result["history_status"] = (
        "Preliminary"
        if active_days < MIN_ACTIVE_DAYS
        else "Scenario estimate available"
    )

    return result


# ==========================================
# DEMAND VELOCITY CLASSIFICATION
# ==========================================

def classify_velocity(df):

    positive = df.loc[
        df["total_units_ordered"] > 0,
        "total_units_ordered"
    ]

    high = positive.quantile(0.75)

    low = positive.quantile(0.25)

    def classify(value):

        if value == 0:

            return "No Recorded Demand"

        if high == low:

            return "Medium Moving"

        if value >= high:

            return "Fast Moving"

        if value <= low:

            return "Slow Moving"

        return "Medium Moving"

    df["demand_velocity"] = (
        df["total_units_ordered"].apply(
            classify
        )
    )

    return df


# ==========================================
# INVENTORY COVERAGE
# ==========================================

def calculate_inventory_coverage(df):

    eligible = (
        (df["observed_active_days"] >= MIN_ACTIVE_DAYS)
        & (df["average_daily_demand"] > 0)
    )

    df["estimated_inventory_days"] = np.nan

    df.loc[
        eligible,
        "estimated_inventory_days"
    ] = (

        df.loc[eligible, "stock_quantity"]

        / df.loc[
            eligible,
            "average_daily_demand"
        ]
    )

    df.loc[
        df["stock_quantity"] == 0,
        "estimated_inventory_days"
    ] = 0

    df["estimated_lead_time_demand"] = np.nan

    df.loc[
        eligible,
        "estimated_lead_time_demand"
    ] = (

        df.loc[
            eligible,
            "average_daily_demand"
        ]

        * df.loc[eligible, "lead_time_days"]
    )

    return df


# ==========================================
# STOCKOUT RISK CLASSIFICATION
# ==========================================

def classify_stockout_risk(row):

    stock = row["stock_quantity"]

    coverage = row["estimated_inventory_days"]

    lead_time = row["lead_time_days"]

    if stock == 0:

        return "Out of Stock"

    if stock <= row["safety_stock"]:

        return "Critical"

    if pd.notna(coverage):

        if coverage <= lead_time:

            return "High Risk"

        if coverage <= lead_time + 7:

            return "Medium Risk"

    if stock <= row["reorder_point"]:

        return "Reorder Required"

    if stock <= row["reorder_point"] * 1.20:

        return "Near Reorder"

    if pd.isna(coverage):

        return "Insufficient Demand History"

    return "Low Risk"


# ==========================================
# EXECUTIVE DEMAND KPIs
# ==========================================

def generate_summary(df, orders):

    top_product = df.sort_values(
        "total_units_ordered",
        ascending=False
    ).iloc[0]

    summary = {

        "total_products": int(len(df)),

        "total_orders": int(
            orders["order_id"].nunique()
        ),

        "total_units_ordered": int(
            orders["quantity"].sum()
        ),

        "total_order_value": round(
            float(orders["revenue"].sum()),
            2
        ),

        "average_order_quantity": round(
            float(
                orders["quantity"].sum()
                / orders["order_id"].nunique()
            ),
            2
        ),

        "fast_moving_products": int(
            (df["demand_velocity"] == "Fast Moving")
            .sum()
        ),

        "medium_moving_products": int(
            (df["demand_velocity"] == "Medium Moving")
            .sum()
        ),

        "slow_moving_products": int(
            (df["demand_velocity"] == "Slow Moving")
            .sum()
        ),

        "out_of_stock_products": int(
            (df["stockout_risk"] == "Out of Stock")
            .sum()
        ),

        "critical_products": int(
            (df["stockout_risk"] == "Critical")
            .sum()
        ),

        "highest_demand_product": str(
            top_product["product_name"]
        ),

        "highest_demand_units": int(
            top_product["total_units_ordered"]
        ),

        "observed_active_days": int(
            df["observed_active_days"].iloc[0]
        ),

        "minimum_active_days": MIN_ACTIVE_DAYS,

        "history_status": str(
            df["history_status"].iloc[0]
        ),

        "first_transaction": str(
            orders["order_timestamp"].min()
        ),

        "latest_transaction": str(
            orders["order_timestamp"].max()
        ),

        "generated_at": datetime.now(
            timezone.utc
        ).isoformat()
    }

    return summary


# ==========================================
# MAIN ANALYTICS PIPELINE
# ==========================================

def run_live_demand():

    print("=" * 55)
    print("REAL-TIME PRODUCT DEMAND ANALYTICS")
    print("=" * 55)

    print("\nConnecting to Neon PostgreSQL...")

    orders, inventory = load_data()

    print("Database connected successfully!")

    print("Order records:", len(orders))

    print("Inventory products:", len(inventory))

    print("\nValidating input data...")

    orders, inventory = validate_data(
        orders,
        inventory
    )

    print("Data validation successful!")

    print("\nCalculating daily demand...")

    daily = calculate_daily_demand(
        orders
    )

    print("Calculating product demand...")

    demand = calculate_product_demand(
        orders,
        inventory,
        daily
    )

    print("Classifying demand velocity...")

    demand = classify_velocity(
        demand
    )

    print("Calculating inventory coverage...")

    demand = calculate_inventory_coverage(
        demand
    )

    demand["stockout_risk"] = demand.apply(
        classify_stockout_risk,
        axis=1
    )

    demand = demand.sort_values(
        "demand_rank"
    )

    summary = generate_summary(
        demand,
        orders
    )

    # ======================================
    # CATEGORY DEMAND
    # ======================================

    category = (
        demand.groupby(
            "category",
            as_index=False,
            dropna=False
        )
        .agg(

            total_products=(
                "product_id",
                "nunique"
            ),

            total_units_ordered=(
                "total_units_ordered",
                "sum"
            ),

            total_order_value=(
                "total_order_value",
                "sum"
            ),

            available_stock=(
                "stock_quantity",
                "sum"
            )
        )
    )

    # ======================================
    # INVENTORY RISK REPORT
    # ======================================

    risk = demand[
        demand["stockout_risk"].isin([
            "Out of Stock",
            "Critical",
            "High Risk",
            "Medium Risk",
            "Near Reorder",
            "Reorder Required"
        ])
    ].copy()

    # ======================================
    # EXPORT REPORTS
    # ======================================

    demand.to_csv(
        REPORT_DIR / "live_product_demand.csv",
        index=False,
        float_format="%.4f"
    )

    daily.to_csv(
        REPORT_DIR / "daily_live_demand.csv",
        index=False
    )

    category.to_csv(
        REPORT_DIR / "category_demand.csv",
        index=False
    )

    risk.to_csv(
        REPORT_DIR / "stockout_risk.csv",
        index=False,
        float_format="%.4f"
    )

    with open(
        REPORT_DIR / "demand_summary.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            summary,
            file,
            indent=4,
            allow_nan=False
        )

    # ======================================
    # DISPLAY RESULTS
    # ======================================

    print("\n" + "=" * 55)
    print("LIVE DEMAND SUMMARY")
    print("=" * 55)

    print(json.dumps(summary, indent=4))

    print("\nPRODUCT DEMAND RANKING")

    print(
        demand[
            [
                "product_name",
                "total_units_ordered",
                "demand_rank",
                "demand_velocity"
            ]
        ].to_string(index=False)
    )

    print("\nINVENTORY COVERAGE")

    print(
        demand[
            [
                "product_name",
                "stock_quantity",
                "average_daily_demand",
                "estimated_inventory_days",
                "stockout_risk"
            ]
        ].round(2).to_string(index=False)
    )

    if summary["observed_active_days"] < MIN_ACTIVE_DAYS:

        print(
            "\nWARNING: Insufficient active days "
            "for demand-based inventory coverage."
        )

    print("\nLive demand analytics completed!")

    print("Reports saved to:", REPORT_DIR)


if __name__ == "__main__":

    run_live_demand()