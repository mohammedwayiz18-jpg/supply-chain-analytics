"""
REAL-TIME SUPPLY CHAIN INTELLIGENCE
Stockout Prediction and Early Warning System
"""

import json
import math

import pandas as pd
import numpy as np

from pathlib import Path
from datetime import datetime, timezone, timedelta


# ==========================================
# PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR
    / "reports"
    / "optimization"
    / "safety_stock_optimization.csv"
)

OUTPUT_DIR = (
    BASE_DIR
    / "reports"
    / "stockout"
)

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

MIN_ACTIVE_DAYS = 7


# ==========================================
# LOAD INVENTORY DATA
# ==========================================

def load_data():

    if not INPUT_FILE.exists():

        raise FileNotFoundError(
            "Run safety_stock_optimizer first."
        )

    df = pd.read_csv(INPUT_FILE)

    if df.empty:

        raise ValueError(
            "Optimization dataset is empty."
        )

    required_columns = [
        "product_id",
        "product_name",
        "category",
        "stock_quantity",
        "average_daily_demand",
        "observed_active_days",
        "lead_time_days",
        "dynamic_safety_stock",
        "dynamic_reorder_point",
        "optimization_status",
        "analysis_timestamp"
    ]

    missing = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing:

        raise ValueError(
            f"Missing columns: {missing}"
        )

    numeric_columns = [
        "stock_quantity",
        "average_daily_demand",
        "observed_active_days",
        "lead_time_days",
        "dynamic_safety_stock",
        "dynamic_reorder_point"
    ]

    for column in numeric_columns:

        df[column] = pd.to_numeric(
            df[column],
            errors="raise"
        )

        if column != "average_daily_demand":

            if (
                df[column].isna().any()
                or not np.isfinite(df[column]).all()
                or (df[column] < 0).any()
            ):

                raise ValueError(
                    f"Invalid values in {column}"
                )

    df["analysis_timestamp"] = pd.to_datetime(
        df["analysis_timestamp"],
        utc=True,
        errors="raise"
    )

    return df


# ==========================================
# PREDICTION ELIGIBILITY
# ==========================================

def prediction_eligibility(row):

    if row["stock_quantity"] == 0:

        return "Already Out of Stock"

    if row["observed_active_days"] < MIN_ACTIVE_DAYS:

        return "Insufficient History"

    if (
        not np.isfinite(row["average_daily_demand"])
        or row["average_daily_demand"] <= 0
    ):

        return "Insufficient Demand"

    if row["optimization_status"] != "Eligible":

        return "Review Required"

    return "Eligible"


# ==========================================
# INVENTORY COVERAGE
# ==========================================

def calculate_inventory_days(row):

    if row["stock_quantity"] == 0:

        return 0.0

    if row["prediction_status"] != "Eligible":

        return np.nan

    return (
        row["stock_quantity"]
        / row["average_daily_demand"]
    )


# ==========================================
# ESTIMATED STOCKOUT DATE
# ==========================================

def calculate_stockout_date(row):

    if row["prediction_status"] != "Eligible":

        return None

    days = row["inventory_days_remaining"]

    if pd.isna(days):

        return None

    stockout_date = (
        row["analysis_timestamp"].to_pydatetime()
        + timedelta(days=float(days))
    )

    return stockout_date.date().isoformat()


# ==========================================
# RECOMMENDED REORDER DATE
# ==========================================

def calculate_reorder_date(row):

    if (
        row["stock_quantity"]
        <= row["dynamic_reorder_point"]
    ):

        return "Review immediately"

    if row["prediction_status"] != "Eligible":

        return None

    units_above_reorder = (
        row["stock_quantity"]
        - row["dynamic_reorder_point"]
    )

    days_until_reorder = (
        units_above_reorder
        / row["average_daily_demand"]
    )

    reorder_date = (
        row["analysis_timestamp"].to_pydatetime()
        + timedelta(
            days=float(days_until_reorder)
        )
    )

    return reorder_date.date().isoformat()


# ==========================================
# STOCKOUT RISK CLASSIFICATION
# ==========================================

def classify_risk(row):

    stock = row["stock_quantity"]

    safety = row["dynamic_safety_stock"]

    reorder = row["dynamic_reorder_point"]

    lead_time = row["lead_time_days"]

    remaining = row["inventory_days_remaining"]

    if stock == 0:

        return "Out of Stock"

    if stock <= safety:

        return "Critical"

    if pd.notna(remaining):

        if remaining <= lead_time:

            return "High Risk"

        if remaining <= lead_time + 7:

            return "Medium Risk"

    if stock <= reorder:

        return "Reorder Required"

    if stock <= reorder * 1.20:

        return "Near Reorder"

    if row["prediction_status"] != "Eligible":

        return "Insufficient History"

    return "Low Risk"


# ==========================================
# ALERT PRIORITY
# ==========================================

def assign_priority(status):

    priority = {

        "Out of Stock": "P1 - Emergency",

        "Critical": "P2 - Critical",

        "High Risk": "P3 - High",

        "Reorder Required": "P3 - High",

        "Medium Risk": "P4 - Medium",

        "Near Reorder": "P4 - Monitor",

        "Insufficient History": "P5 - Data Required",

        "Low Risk": "P6 - Normal"
    }

    return priority.get(
        status,
        "Review Required"
    )


# ==========================================
# BUSINESS RECOMMENDATIONS
# ==========================================

def generate_action(row):

    status = row["stockout_risk"]

    actions = {

        "Out of Stock":
            "Review emergency procurement",

        "Critical":
            "Review urgent replenishment",

        "High Risk":
            "Review expedited supplier delivery",

        "Reorder Required":
            "Review purchase requirements",

        "Medium Risk":
            "Plan upcoming replenishment",

        "Near Reorder":
            "Monitor inventory daily",

        "Insufficient History":
            "Collect additional demand history",

        "Low Risk":
            "Continue routine monitoring"
    }

    return actions.get(
        status,
        "Manual review required"
    )


# ==========================================
# STOCKOUT ANALYTICS ENGINE
# ==========================================

def generate_predictions(df):

    df = df.copy()

    df["prediction_status"] = df.apply(
        prediction_eligibility,
        axis=1
    )

    df["inventory_days_remaining"] = df.apply(
        calculate_inventory_days,
        axis=1
    )

    df["estimated_stockout_date"] = df.apply(
        calculate_stockout_date,
        axis=1
    )

    df["recommended_reorder_date"] = df.apply(
        calculate_reorder_date,
        axis=1
    )

    df["stockout_risk"] = df.apply(
        classify_risk,
        axis=1
    )

    df["alert_priority"] = (
        df["stockout_risk"].apply(
            assign_priority
        )
    )

    df["recommended_action"] = df.apply(
        generate_action,
        axis=1
    )

    df["units_above_safety_stock"] = (
        df["stock_quantity"]
        - df["dynamic_safety_stock"]
    )

    df["units_above_reorder_point"] = (
        df["stock_quantity"]
        - df["dynamic_reorder_point"]
    )

    df["stock_shortfall"] = (
        df["dynamic_reorder_point"]
        - df["stock_quantity"]
    ).clip(lower=0)

    df["inventory_days_remaining"] = (
        df["inventory_days_remaining"].round(2)
    )

    df["report_generated_at"] = (
        datetime.now(timezone.utc).isoformat()
    )

    return df.sort_values(
        ["alert_priority", "stock_quantity"]
    )


# ==========================================
# EXECUTIVE SUMMARY
# ==========================================

def generate_summary(df):

    total = len(df)

    eligible = int(
        (df["prediction_status"] == "Eligible").sum()
    )

    summary = {

        "total_products": int(total),

        "prediction_eligible_products": eligible,

        "prediction_coverage_pct": round(
            eligible / total * 100,
            2
        ),

        "total_available_stock": int(
            df["stock_quantity"].sum()
        ),

        "out_of_stock_products": int(
            (
                df["stockout_risk"]
                == "Out of Stock"
            ).sum()
        ),

        "critical_products": int(
            (
                df["stockout_risk"]
                == "Critical"
            ).sum()
        ),

        "high_risk_products": int(
            (
                df["stockout_risk"]
                == "High Risk"
            ).sum()
        ),

        "medium_risk_products": int(
            (
                df["stockout_risk"]
                == "Medium Risk"
            ).sum()
        ),

        "near_reorder_products": int(
            (
                df["stockout_risk"]
                == "Near Reorder"
            ).sum()
        ),

        "insufficient_history_products": int(
            (
                df["prediction_status"]
                == "Insufficient History"
            ).sum()
        ),

        "total_stock_shortfall": int(
            df["stock_shortfall"].sum()
        ),

        "minimum_active_days": MIN_ACTIVE_DAYS,

        "generated_at": datetime.now(
            timezone.utc
        ).isoformat()
    }

    return summary


# ==========================================
# MAIN EXECUTION
# ==========================================

def run_stockout_prediction():

    print("=" * 60)
    print("STOCKOUT PREDICTION AND EARLY WARNING SYSTEM")
    print("=" * 60)

    print("\nLoading optimization data...")

    df = load_data()

    print("Products loaded:", len(df))

    print("\nChecking prediction eligibility...")

    predictions = generate_predictions(df)

    print("Analyzing stockout risks...")

    summary = generate_summary(predictions)

    # ======================================
    # PRIORITY ALERTS
    # ======================================

    alerts = predictions[
        predictions["stockout_risk"].isin(
            [
                "Out of Stock",
                "Critical",
                "High Risk",
                "Medium Risk",
                "Reorder Required",
                "Near Reorder"
            ]
        )
    ].copy()

    # ======================================
    # PREDICTION READY PRODUCTS
    # ======================================

    eligible = predictions[
        predictions["prediction_status"]
        == "Eligible"
    ].copy()

    # ======================================
    # SAVE REPORTS
    # ======================================

    predictions.to_csv(
        OUTPUT_DIR / "stockout_predictions.csv",
        index=False
    )

    alerts.to_csv(
        OUTPUT_DIR / "stockout_alerts.csv",
        index=False
    )

    eligible.to_csv(
        OUTPUT_DIR / "eligible_predictions.csv",
        index=False
    )

    with open(
        OUTPUT_DIR / "stockout_summary.json",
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

    print("\n" + "=" * 60)
    print("STOCKOUT PREDICTION SUMMARY")
    print("=" * 60)

    print(
        json.dumps(
            summary,
            indent=4
        )
    )

    print("\nPRIORITY INVENTORY ALERTS")

    print(
        alerts[
            [
                "product_name",
                "stock_quantity",
                "stockout_risk",
                "alert_priority",
                "recommended_action"
            ]
        ].to_string(index=False)
    )

    print("\nPREDICTION ELIGIBILITY")

    print(
        predictions[
            [
                "product_name",
                "observed_active_days",
                "prediction_status"
            ]
        ].to_string(index=False)
    )

    if eligible.empty:

        print(
            "\nNOTICE: Insufficient demand history "
            "for future stockout dates."
        )

        print(
            "Inventory policy alerts remain active."
        )

    print("\nStockout analysis completed!")

    print("Reports saved to:", OUTPUT_DIR)


if __name__ == "__main__":

    run_stockout_prediction()