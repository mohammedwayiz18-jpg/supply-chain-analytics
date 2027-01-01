"""
SUPPLY CHAIN INTELLIGENCE SYSTEM
Automated Purchase Recommendation Engine
"""

import json
import math
import pandas as pd
import numpy as np

from pathlib import Path
from datetime import datetime, timezone


# ==========================================
# PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR
    / "reports"
    / "simulation_optimization"
    / "stockout_predictions.csv"
)

OUTPUT_DIR = (
    BASE_DIR
    / "reports"
    / "procurement"
)

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

REVIEW_PERIOD_DAYS = 7


# ==========================================
# LOAD AND VALIDATE DATA
# ==========================================

def load_data():

    if not INPUT_FILE.exists():

        raise FileNotFoundError(
            "Run simulation_optimizer first."
        )

    df = pd.read_csv(INPUT_FILE)

    if df.empty:

        raise ValueError(
            "Stockout prediction report is empty."
        )

    required_columns = [
        "product_id",
        "product_name",
        "category",
        "stock_quantity",
        "average_daily_demand",
        "lead_time_days",
        "dynamic_safety_stock",
        "dynamic_reorder_point",
        "stockout_risk",
        "optimization_status",
        "data_source"
    ]

    missing = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing:

        raise ValueError(
            f"Missing columns: {missing}"
        )

    if df["product_id"].duplicated().any():

        raise ValueError(
            "Duplicate product IDs detected."
        )

    if not (
        df["data_source"] == "Synthetic Simulation"
    ).all():

        raise ValueError(
            "Expected synthetic simulation data."
        )

    numeric_columns = [
        "stock_quantity",
        "average_daily_demand",
        "lead_time_days",
        "dynamic_safety_stock",
        "dynamic_reorder_point"
    ]

    for column in numeric_columns:

        df[column] = pd.to_numeric(
            df[column],
            errors="raise"
        )

        if (
            df[column].isna().any()
            or not np.isfinite(df[column]).all()
            or (df[column] < 0).any()
        ):

            raise ValueError(
                f"Invalid values in {column}"
            )

    return df


# ==========================================
# TARGET INVENTORY CALCULATION
# ==========================================

def calculate_target_stock(row):

    daily_demand = row["average_daily_demand"]

    lead_time = row["lead_time_days"]

    safety_stock = row["dynamic_safety_stock"]

    target_stock = (
        daily_demand
        * (lead_time + REVIEW_PERIOD_DAYS)
        + safety_stock
    )

    return math.ceil(target_stock)


# ==========================================
# PURCHASE QUANTITY CALCULATION
# ==========================================

def calculate_purchase_quantity(row):

    if row["optimization_status"] != "Eligible":

        return 0

    current_stock = row["stock_quantity"]

    reorder_point = row["dynamic_reorder_point"]

    target_stock = row["target_inventory"]

    if current_stock <= reorder_point:

        return max(
            0,
            math.ceil(
                target_stock - current_stock
            )
        )

    return 0


# ==========================================
# PROCUREMENT PRIORITY
# ==========================================

def procurement_priority(row):

    if row["optimization_status"] != "Eligible":

        return "P0 - Manual Review"

    stock = row["stock_quantity"]

    safety = row["dynamic_safety_stock"]

    reorder = row["dynamic_reorder_point"]

    risk = row["stockout_risk"]

    if stock == 0:

        return "P1 - Emergency"

    if stock <= safety:

        return "P2 - Critical"

    if risk == "High Risk":

        return "P3 - Urgent"

    if stock <= reorder:

        return "P4 - Standard Purchase"

    if risk in [
        "Medium Risk",
        "Near Reorder"
    ]:

        return "P5 - Monitor"

    return "P6 - Normal"


# ==========================================
# BUSINESS RECOMMENDATIONS
# ==========================================

def generate_action(row):

    priority = row["procurement_priority"]

    quantity = int(
        row["recommended_purchase_units"]
    )

    if priority == "P0 - Manual Review":

        return "Review demand assumptions manually"

    if priority == "P1 - Emergency":

        return (
            f"Review emergency procurement "
            f"of {quantity} units"
        )

    if priority == "P2 - Critical":

        return (
            f"Review critical purchase "
            f"of {quantity} units"
        )

    if priority == "P3 - Urgent":

        return (
            f"Review expedited purchase "
            f"of {quantity} units"
        )

    if priority == "P4 - Standard Purchase":

        return (
            f"Review standard purchase "
            f"of {quantity} units"
        )

    if priority == "P5 - Monitor":

        return "Monitor demand and supplier availability"

    return "No immediate purchase required"


# ==========================================
# PURCHASE RECOMMENDATION ENGINE
# ==========================================

def generate_recommendations(df):

    df = df.copy()

    df["review_period_days"] = REVIEW_PERIOD_DAYS

    df["lead_time_demand"] = (
        df["average_daily_demand"]
        * df["lead_time_days"]
    ).round(2)

    df["review_period_demand"] = (
        df["average_daily_demand"]
        * REVIEW_PERIOD_DAYS
    ).round(2)

    df["target_inventory"] = df.apply(
        calculate_target_stock,
        axis=1
    )

    df["recommended_purchase_units"] = df.apply(
        calculate_purchase_quantity,
        axis=1
    )

    df["purchase_required"] = (
        df["recommended_purchase_units"] > 0
    )

    df["projected_inventory"] = (
        df["stock_quantity"]
        + df["recommended_purchase_units"]
    )

    df["current_inventory_days"] = (

        df["stock_quantity"]

        / df["average_daily_demand"].replace(
            0,
            np.nan
        )
    ).round(2)

    df["projected_inventory_days"] = (

        df["projected_inventory"]

        / df["average_daily_demand"].replace(
            0,
            np.nan
        )
    ).round(2)

    df["procurement_priority"] = df.apply(
        procurement_priority,
        axis=1
    )

    df["recommended_action"] = df.apply(
        generate_action,
        axis=1
    )

    df["purchase_status"] = np.where(
        df["purchase_required"],
        "Pending Review",
        "No Purchase Proposed"
    )

    df["generated_at"] = (
        datetime.now(timezone.utc).isoformat()
    )

    return df.sort_values(
        [
            "procurement_priority",
            "recommended_purchase_units"
        ],
        ascending=[True, False]
    )


# ==========================================
# CATEGORY PROCUREMENT ANALYSIS
# ==========================================

def category_analysis(df):

    category = (
        df.groupby(
            "category",
            as_index=False
        )
        .agg(

            total_products=(
                "product_id",
                "nunique"
            ),

            available_stock=(
                "stock_quantity",
                "sum"
            ),

            recommended_purchase_units=(
                "recommended_purchase_units",
                "sum"
            ),

            projected_inventory=(
                "projected_inventory",
                "sum"
            ),

            products_requiring_purchase=(
                "purchase_required",
                "sum"
            )
        )
    )

    return category.sort_values(
        "recommended_purchase_units",
        ascending=False
    )


# ==========================================
# EXECUTIVE PROCUREMENT SUMMARY
# ==========================================

def generate_summary(df):

    purchases = df[
        df["purchase_required"]
    ]

    total_stock = int(
        df["stock_quantity"].sum()
    )

    purchase_units = int(
        df["recommended_purchase_units"].sum()
    )

    projected_stock = int(
        df["projected_inventory"].sum()
    )

    summary = {

        "data_source": "Synthetic Simulation",

        "total_products": int(len(df)),

        "review_period_days": REVIEW_PERIOD_DAYS,

        "current_inventory_units": total_stock,

        "products_requiring_purchase": int(
            len(purchases)
        ),

        "products_without_purchase": int(
            len(df) - len(purchases)
        ),

        "recommended_purchase_units": (
            purchase_units
        ),

        "projected_inventory_units": (
            projected_stock
        ),

        "emergency_purchases": int(
            (
                df["procurement_priority"]
                == "P1 - Emergency"
            ).sum()
        ),

        "critical_purchases": int(
            (
                df["procurement_priority"]
                == "P2 - Critical"
            ).sum()
        ),

        "urgent_purchases": int(
            (
                df["procurement_priority"]
                == "P3 - Urgent"
            ).sum()
        ),

        "standard_purchases": int(
            (
                df["procurement_priority"]
                == "P4 - Standard Purchase"
            ).sum()
        ),

        "monitoring_products": int(
            (
                df["procurement_priority"]
                == "P5 - Monitor"
            ).sum()
        ),

        "inventory_increase_pct": (
            round(
                purchase_units / total_stock * 100,
                2
            )
            if total_stock > 0
            else None
        ),

        "purchase_approval_status": (
            "Simulation - Review Only"
        ),

        "generated_at": datetime.now(
            timezone.utc
        ).isoformat()
    }

    return summary


# ==========================================
# MAIN EXECUTION
# ==========================================

def run_purchase_engine():

    print("=" * 65)

    print("AUTOMATED PURCHASE RECOMMENDATION ENGINE")

    print("=" * 65)

    print("\nLoading inventory predictions...")

    df = load_data()

    print("Products loaded:", len(df))

    print("\nCalculating target inventory...")

    recommendations = generate_recommendations(
        df
    )

    print("Generating purchase recommendations...")

    purchases = recommendations[
        recommendations["purchase_required"]
    ].copy()

    print("Analyzing procurement categories...")

    category = category_analysis(
        recommendations
    )

    summary = generate_summary(
        recommendations
    )

    # ======================================
    # VALIDATION
    # ======================================

    expected_stock = (
        summary["current_inventory_units"]
        + summary["recommended_purchase_units"]
    )

    if expected_stock != summary[
        "projected_inventory_units"
    ]:

        raise ValueError(
            "Projected inventory mismatch."
        )

    # ======================================
    # SAVE REPORTS
    # ======================================

    recommendations.to_csv(
        OUTPUT_DIR / "purchase_recommendations.csv",
        index=False
    )

    purchases.to_csv(
        OUTPUT_DIR / "proposed_purchase_orders.csv",
        index=False
    )

    category.to_csv(
        OUTPUT_DIR / "category_procurement.csv",
        index=False
    )

    with open(
        OUTPUT_DIR / "procurement_summary.json",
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

    print("\n" + "=" * 65)

    print("PROCUREMENT EXECUTIVE SUMMARY")

    print("=" * 65)

    print(
        json.dumps(
            summary,
            indent=4
        )
    )

    print("\nRECOMMENDED PURCHASES")

    print(
        purchases[
            [
                "product_name",
                "stock_quantity",
                "target_inventory",
                "recommended_purchase_units",
                "procurement_priority"
            ]
        ].to_string(index=False)
    )

    print("\nBUSINESS RECOMMENDATIONS")

    print(
        recommendations[
            [
                "product_name",
                "recommended_action"
            ]
        ].to_string(index=False)
    )

    print("\nCATEGORY PROCUREMENT ANALYSIS")

    print(
        category.to_string(index=False)
    )

    print("\n" + "=" * 65)

    print("PURCHASE RECOMMENDATIONS COMPLETED")

    print("=" * 65)

    print("\nReports saved to:", OUTPUT_DIR)


if __name__ == "__main__":

    run_purchase_engine()