import json
import numpy as np
import pandas as pd

from pathlib import Path


# ==========================================
# PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR / "data" / "processed"
    / "daily_demand.csv"
)

REPORT_DIR = BASE_DIR / "reports" / "forecasting"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

FORECAST_DAYS = 30

MODELS = [
    "Moving Average",
    "Exponential Smoothing",
    "Naive"
]


# ==========================================
# FORECASTING MODELS
# ==========================================

def predict(series, model, days):

    if model == "Moving Average":

        value = series.tail(14).mean()

    elif model == "Exponential Smoothing":

        value = series.ewm(
            alpha=0.3,
            adjust=False
        ).mean().iloc[-1]

    elif model == "Naive":

        value = series.iloc[-1]

    else:

        raise ValueError("Unknown model")

    return np.repeat(
        max(float(value), 0),
        days
    )


# ==========================================
# MODEL EVALUATION
# ==========================================

def evaluate(actual, predicted):

    actual = np.asarray(actual, dtype=float)

    predicted = np.asarray(predicted, dtype=float)

    errors = np.abs(actual - predicted)

    mae = float(errors.mean())

    rmse = float(
        np.sqrt(np.mean(errors ** 2))
    )

    total = float(actual.sum())

    wape = (
        float(errors.sum() / total * 100)
        if total > 0 else None
    )

    return {
        "MAE": mae,
        "RMSE": rmse,
        "WAPE": wape
    }


# ==========================================
# MODEL SELECTION
# ==========================================

def backtest(series, days, info, comparison, scope):

    train = series.iloc[:-2 * days]

    validation = series.iloc[-2 * days:-days]

    test = series.iloc[-days:]

    scores = {}

    for model in MODELS:

        prediction = predict(
            train,
            model,
            days
        )

        metrics = evaluate(
            validation,
            prediction
        )

        scores[model] = metrics["MAE"]

        comparison.append({
            **info,
            "scope": scope,
            "model": model,
            "validation_days": days,
            **metrics
        })

    best_model = min(
        scores,
        key=scores.get
    )

    test_prediction = predict(
        series.iloc[:-days],
        best_model,
        days
    )

    test_metrics = evaluate(
        test,
        test_prediction
    )

    return {
        **info,
        "best_model": best_model,
        "test_days": days,
        "test_start": test.index.min(),
        "test_end": test.index.max(),
        **test_metrics
    }


# ==========================================
# MAIN FORECASTING ENGINE
# ==========================================

def run_forecasting():

    print("=" * 50)
    print("SUPPLY CHAIN DEMAND FORECASTING")
    print("=" * 50)

    print("\nLoading historical demand data...")

    df = pd.read_csv(
        INPUT_FILE,
        parse_dates=["order_date"]
    )

    if df.empty:
        raise ValueError("Demand dataset is empty.")

    df["daily_demand"] = pd.to_numeric(
        df["daily_demand"],
        errors="raise"
    )

    if (
        df["order_date"].isna().any()
        or df["product_id"].isna().any()
        or not np.isfinite(df["daily_demand"]).all()
        or (df["daily_demand"] < 0).any()
    ):
        raise ValueError("Invalid demand records found.")

    dataset_end = df["order_date"].max()

    forecasts = []
    performance = []
    comparison = []
    historical = []
    skipped = []
    eligibility = []

    print(
        "Total products:",
        df["product_id"].nunique()
    )

    print("Dataset end date:", dataset_end)

    future_dates = pd.date_range(
        start=dataset_end + pd.Timedelta(days=1),
        periods=FORECAST_DAYS,
        freq="D"
    )

    # ======================================
    # PRODUCT PROCESSING
    # ======================================

    for product_id, group in df.groupby("product_id"):

        group = group.sort_values("order_date")

        product_name = group["product_name"].iloc[-1]

        category = group["category_name"].iloc[-1]

        info = {
            "product_id": product_id,
            "product_name": product_name,
            "category_name": category
        }

        print("\nProcessing:", product_name)

        daily = (
            group.groupby("order_date")["daily_demand"]
            .sum()
            .sort_index()
        )

        positive = daily[daily > 0]

        if positive.empty:

            skipped.append({
                **info,
                "reason": "No positive demand"
            })

            eligibility.append({
                **info,
                "status": "No positive demand"
            })

            continue

        first_date = positive.index.min()

        last_date = positive.index.max()

        inactive_days = (
            dataset_end - last_date
        ).days

        # Missing dates assumed to have zero recorded sales

        dates = pd.date_range(
            start=first_date,
            end=dataset_end,
            freq="D"
        )

        daily = daily.reindex(
            dates,
            fill_value=0
        ).astype(float)

        history_days = len(daily)

        active_days = len(positive)

        # ==================================
        # HISTORICAL BACKTESTING
        # ==================================

        if history_days >= 120:

            historical_result = backtest(
                daily.iloc[:120],
                30,
                info,
                comparison,
                "Historical"
            )

            historical.append(
                historical_result
            )

        # ==================================
        # PRODUCT ELIGIBILITY
        # ==================================

        status = "Eligible"

        if inactive_days > 30:

            status = "No recent demand"

        elif history_days < 7 or active_days < 2:

            status = "Insufficient history"

        eligibility.append({
            **info,
            "first_date": first_date,
            "last_date": last_date,
            "history_days": history_days,
            "active_days": active_days,
            "inactive_days": inactive_days,
            "status": status
        })

        if status != "Eligible":

            skipped.append({
                **info,
                "reason": status
            })

            continue

        # ==================================
        # ADAPTIVE EVALUATION PERIOD
        # ==================================

        if history_days >= 120:

            test_days = 30

        elif history_days >= 56:

            test_days = 14

        elif history_days >= 28:

            test_days = 7

        else:

            test_days = 0

        if test_days > 0:

            result = backtest(
                daily,
                test_days,
                info,
                comparison,
                "Dataset End"
            )

            result["evaluation"] = "Held out"

        else:

            result = {
                **info,
                "best_model": "Moving Average",
                "test_days": 0,
                "test_start": None,
                "test_end": None,
                "MAE": None,
                "RMSE": None,
                "WAPE": None,
                "evaluation": "Untested baseline"
            }

        best_model = result["best_model"]

        # ==================================
        # FUTURE DEMAND FORECAST
        # ==================================

        future = predict(
            daily,
            best_model,
            FORECAST_DAYS
        )

        for date, demand in zip(
            future_dates,
            future
        ):

            forecasts.append({
                **info,
                "forecast_date": date,
                "predicted_demand": float(demand),
                "selected_model": best_model
            })

        result.update({
            "history_days": history_days,
            "forecast_7_days": float(future[:7].sum()),
            "forecast_14_days": float(future[:14].sum()),
            "forecast_30_days": float(future.sum())
        })

        performance.append(result)

        print("Selected Model:", best_model)

        print(
            "7-Day Forecast:",
            round(float(future[:7].sum()), 2)
        )

        print(
            "14-Day Forecast:",
            round(float(future[:14].sum()), 2)
        )

        print(
            "30-Day Forecast:",
            round(float(future.sum()), 2)
        )

    # ======================================
    # SAVE FORECASTING REPORTS
    # ======================================

    product_columns = [
        "product_id",
        "product_name",
        "category_name"
    ]

    test_columns = product_columns + [
        "best_model",
        "test_days",
        "test_start",
        "test_end",
        "MAE",
        "RMSE",
        "WAPE"
    ]

    pd.DataFrame(
        forecasts,
        columns=product_columns + [
            "forecast_date",
            "predicted_demand",
            "selected_model"
        ]
    ).to_csv(
        REPORT_DIR / "demand_forecast.csv",
        index=False
    )

    pd.DataFrame(
        performance,
        columns=test_columns + [
            "evaluation",
            "history_days",
            "forecast_7_days",
            "forecast_14_days",
            "forecast_30_days"
        ]
    ).to_csv(
        REPORT_DIR / "forecast_performance.csv",
        index=False
    )

    pd.DataFrame(
        comparison,
        columns=product_columns + [
            "scope",
            "model",
            "validation_days",
            "MAE",
            "RMSE",
            "WAPE"
        ]
    ).to_csv(
        REPORT_DIR / "model_comparison.csv",
        index=False
    )

    pd.DataFrame(
        historical,
        columns=test_columns
    ).to_csv(
        REPORT_DIR / "historical_backtests.csv",
        index=False
    )

    pd.DataFrame(
        skipped,
        columns=product_columns + ["reason"]
    ).to_csv(
        REPORT_DIR / "skipped_products.csv",
        index=False
    )

    pd.DataFrame(
        eligibility
    ).to_csv(
        REPORT_DIR / "product_eligibility.csv",
        index=False
    )

    # ======================================
    # EXECUTIVE SUMMARY
    # ======================================

    tested = [
        row for row in performance
        if row["test_days"] > 0
    ]

    summary = {

        "total_products": int(
            df["product_id"].nunique()
        ),

        "products_forecasted": len(performance),

        "products_skipped": len(skipped),

        "historical_backtests": len(historical),

        "products_tested_at_dataset_end": len(tested),

        "untested_baselines": (
            len(performance) - len(tested)
        ),

        "historical_end_date": str(
            dataset_end.date()
        ),

        "forecast_start": str(
            future_dates[0].date()
        ),

        "forecast_end": str(
            future_dates[-1].date()
        ),

        "forecast_days": FORECAST_DAYS,

        "average_mae": (
            round(float(np.mean([
                r["MAE"] for r in tested
            ])), 4)
            if tested else None
        ),

        "average_rmse": (
            round(float(np.mean([
                r["RMSE"] for r in tested
            ])), 4)
            if tested else None
        ),

        "total_forecast_7_days": (
            round(sum(
                r["forecast_7_days"]
                for r in performance
            ), 2)
            if performance else None
        ),

        "total_forecast_14_days": (
            round(sum(
                r["forecast_14_days"]
                for r in performance
            ), 2)
            if performance else None
        ),

        "total_forecast_30_days": (
            round(sum(
                r["forecast_30_days"]
                for r in performance
            ), 2)
            if performance else None
        ),

        "model_selection": {
            model: sum(
                r["best_model"] == model
                for r in performance
            )
            for model in MODELS
        }
    }

    with open(
        REPORT_DIR / "forecast_summary.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            summary,
            file,
            indent=4,
            allow_nan=False
        )

    print("\n" + "=" * 50)
    print("DEMAND FORECASTING COMPLETED")
    print("=" * 50)

    print(json.dumps(summary, indent=4))

    print("\nReports saved successfully!")

    if not performance:

        print(
            "No recent products qualified. "
            "Check product_eligibility.csv."
        )


if __name__ == "__main__":

    run_forecasting()