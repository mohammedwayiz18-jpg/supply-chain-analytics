"""
SUPPLY CHAIN INTELLIGENCE SYSTEM
Forecast Accuracy Evaluation Engine
"""

import json
import numpy as np
import pandas as pd

from pathlib import Path
from datetime import datetime, timezone


# ==========================================
# PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_DIR = BASE_DIR / "reports" / "simulation"

OUTPUT_DIR = (
    BASE_DIR / "reports" / "forecast_evaluation"
)

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

MODELS = [
    "Naive",
    "Moving Average",
    "Weighted Moving Average",
    "Exponential Smoothing",
    "Seasonal Naive"
]

VALIDATION_DAYS = 30

FORECAST_DAYS = 30


# ==========================================
# LOAD AND VALIDATE DATA
# ==========================================

def load_data():

    train = pd.read_csv(
        INPUT_DIR / "training_demand.csv",
        parse_dates=["order_date"]
    )

    test = pd.read_csv(
        INPUT_DIR / "testing_demand.csv",
        parse_dates=["order_date"]
    )

    for df in [train, test]:

        required = [
            "product_id",
            "product_name",
            "order_date",
            "daily_demand",
            "data_source"
        ]

        missing = [
            col for col in required
            if col not in df.columns
        ]

        if missing:

            raise ValueError(
                f"Missing columns: {missing}"
            )

        if df.empty:

            raise ValueError("Empty dataset.")

        if df[required].isna().any().any():

            raise ValueError("Missing data detected.")

        if df.duplicated(
            ["product_id", "order_date"]
        ).any():

            raise ValueError(
                "Duplicate product-date records."
            )

        if not (
            df["data_source"] == "Synthetic Simulation"
        ).all():

            raise ValueError(
                "Unexpected data source."
            )

        df["daily_demand"] = pd.to_numeric(
            df["daily_demand"],
            errors="raise"
        )

        if (
            not np.isfinite(df["daily_demand"]).all()
            or (df["daily_demand"] < 0).any()
        ):

            raise ValueError(
                "Invalid demand quantities."
            )

    if set(train["product_id"]) != set(
        test["product_id"]
    ):

        raise ValueError(
            "Training and testing products differ."
        )

    if train["order_date"].max() >= test[
        "order_date"
    ].min():

        raise ValueError(
            "Training and testing dates overlap."
        )

    for dataset, expected_days in [
        (train, 60),
        (test, 30)
    ]:

        counts = dataset.groupby(
            "product_id"
        )["order_date"].nunique()

        if not (counts == expected_days).all():

            raise ValueError(
                "Unexpected product history length."
            )

        expected_dates = pd.date_range(
            dataset["order_date"].min(),
            periods=expected_days,
            freq="D"
        )

        if set(dataset["order_date"]) != set(
            expected_dates
        ):

            raise ValueError(
                "Missing or irregular daily dates."
            )

    if (
        train["order_date"].max()
        + pd.Timedelta(days=1)
        != test["order_date"].min()
    ):

        raise ValueError(
            "Gap between training and testing periods."
        )

    return train, test


# ==========================================
# FORECASTING MODELS
# ==========================================

def forecast(series, model, days):

    values = np.asarray(
        series,
        dtype=float
    )

    if model == "Naive":

        predictions = np.repeat(
            values[-1],
            days
        )

    elif model == "Moving Average":

        predictions = np.repeat(
            values[-14:].mean(),
            days
        )

    elif model == "Weighted Moving Average":

        recent = values[-14:]

        weights = np.arange(
            1,
            len(recent) + 1
        )

        weighted_mean = np.average(
            recent,
            weights=weights
        )

        predictions = np.repeat(
            weighted_mean,
            days
        )

    elif model == "Exponential Smoothing":

        smoothed = pd.Series(values).ewm(
            alpha=0.30,
            adjust=False
        ).mean()

        predictions = np.repeat(
            smoothed.iloc[-1],
            days
        )

    elif model == "Seasonal Naive":

        predictions = np.resize(
            values[-7:],
            days
        )

    else:

        raise ValueError(
            f"Unknown model: {model}"
        )

    return np.maximum(
        predictions,
        0
    )


# ==========================================
# EVALUATION METRICS
# ==========================================

def evaluate(actual, predicted):

    actual = np.asarray(
        actual,
        dtype=float
    )

    predicted = np.asarray(
        predicted,
        dtype=float
    )

    errors = predicted - actual

    absolute_errors = np.abs(errors)

    mae = float(
        absolute_errors.mean()
    )

    rmse = float(
        np.sqrt(np.mean(errors ** 2))
    )

    actual_total = float(actual.sum())

    wape = (
        float(
            absolute_errors.sum()
            / actual_total * 100
        )
        if actual_total > 0
        else None
    )

    bias = float(errors.mean())

    return {

        "MAE": mae,

        "RMSE": rmse,

        "WAPE": wape,

        "Forecast_Bias": bias
    }


# ==========================================
# MODEL EVALUATION PIPELINE
# ==========================================

def run_evaluation():

    print("=" * 60)

    print("FORECAST ACCURACY EVALUATION")

    print("=" * 60)

    print("\nLoading simulation datasets...")

    training, testing = load_data()

    print("Training records:", len(training))

    print("Testing records:", len(testing))

    print(
        "Total products:",
        training["product_id"].nunique()
    )

    comparison = []

    performance = []

    predictions = []

    future_forecasts = []

    # ======================================
    # PRODUCT-LEVEL MODEL EVALUATION
    # ======================================

    for product_id, group in training.groupby(
        "product_id"
    ):

        group = group.sort_values(
            "order_date"
        )

        product_name = group[
            "product_name"
        ].iloc[0]

        print("\nEvaluating:", product_name)

        product_test = testing[
            testing["product_id"] == product_id
        ].sort_values("order_date")

        full_training = group[
            "daily_demand"
        ].to_numpy()

        train = full_training[:-VALIDATION_DAYS]

        validation = full_training[-VALIDATION_DAYS:]

        actual_test = product_test[
            "daily_demand"
        ].to_numpy()

        scores = {}

        # ==================================
        # MODEL SELECTION USING VALIDATION
        # ==================================

        for model in MODELS:

            validation_prediction = forecast(
                train,
                model,
                len(validation)
            )

            metrics = evaluate(
                validation,
                validation_prediction
            )

            scores[model] = metrics["MAE"]

            comparison.append({

                "product_id": product_id,

                "product_name": product_name,

                "model": model,

                "evaluation_period": "Validation",

                **metrics
            })

        best_model = min(
            scores,
            key=scores.get
        )

        print("Selected model:", best_model)

        # ==================================
        # INDEPENDENT TEST EVALUATION
        # ==================================

        test_prediction = forecast(
            full_training,
            best_model,
            len(actual_test)
        )

        test_metrics = evaluate(
            actual_test,
            test_prediction
        )

        # Naive benchmark

        baseline_prediction = forecast(
            full_training,
            "Naive",
            len(actual_test)
        )

        baseline_metrics = evaluate(
            actual_test,
            baseline_prediction
        )

        baseline_mae = baseline_metrics["MAE"]

        improvement = (

            (
                baseline_mae
                - test_metrics["MAE"]
            )

            / baseline_mae * 100

            if baseline_mae > 0
            else None
        )

        performance.append({

            "product_id": product_id,

            "product_name": product_name,

            "best_model": best_model,

            "actual_demand": float(
                actual_test.sum()
            ),

            "predicted_demand": float(
                test_prediction.sum()
            ),

            "baseline_mae": baseline_mae,

            "mae_improvement_pct": improvement,

            **test_metrics
        })

        print(
            "MAE:",
            round(test_metrics["MAE"], 3)
        )

        print(
            "RMSE:",
            round(test_metrics["RMSE"], 3)
        )

        print(
            "WAPE:",
            test_metrics["WAPE"]
        )

        # ==================================
        # SAVE DAILY TEST PREDICTIONS
        # ==================================

        for date, actual, predicted, baseline in zip(

            product_test["order_date"],

            actual_test,

            test_prediction,

            baseline_prediction
        ):

            predictions.append({

                "product_id": product_id,

                "product_name": product_name,

                "order_date": date,

                "actual_demand": float(actual),

                "predicted_demand": float(predicted),

                "baseline_demand": float(baseline),

                "absolute_error": float(
                    abs(actual - predicted)
                ),

                "best_model": best_model,

                "data_source": "Synthetic Simulation"
            })

        # ==================================
        # REFIT USING ALL 90 DAYS
        # ==================================

        combined = np.concatenate(
            [full_training, actual_test]
        )

        future = forecast(
            combined,
            best_model,
            FORECAST_DAYS
        )

        future_dates = pd.date_range(

            start=(
                product_test["order_date"].max()
                + pd.Timedelta(days=1)
            ),

            periods=FORECAST_DAYS,

            freq="D"
        )

        for date, demand in zip(
            future_dates,
            future
        ):

            future_forecasts.append({

                "product_id": product_id,

                "product_name": product_name,

                "forecast_date": date,

                "predicted_demand": float(demand),

                "selected_model": best_model,

                "data_source": "Synthetic Simulation"
            })

    # ======================================
    # CREATE REPORT DATAFRAMES
    # ======================================

    comparison_df = pd.DataFrame(comparison)

    performance_df = pd.DataFrame(performance)

    prediction_df = pd.DataFrame(predictions)

    future_df = pd.DataFrame(future_forecasts)

    # ======================================
    # OVERALL TEST METRICS
    # ======================================

    overall = evaluate(

        prediction_df["actual_demand"],

        prediction_df["predicted_demand"]
    )

    baseline = evaluate(

        prediction_df["actual_demand"],

        prediction_df["baseline_demand"]
    )

    overall_improvement = (

        (
            baseline["MAE"]
            - overall["MAE"]
        )

        / baseline["MAE"] * 100

        if baseline["MAE"] > 0
        else None
    )

    # ======================================
    # MODEL COMPARISON SUMMARY
    # ======================================

    model_summary = (

        comparison_df.groupby(
            "model",
            as_index=False
        )
        .agg(

            average_mae=("MAE", "mean"),

            average_rmse=("RMSE", "mean"),

            average_wape=("WAPE", "mean"),

            average_bias=("Forecast_Bias", "mean")
        )
        .sort_values("average_mae")
    )

    # ======================================
    # EXECUTIVE SUMMARY
    # ======================================

    summary = {

        "data_source": "Synthetic Simulation",

        "total_products": int(
            len(performance_df)
        ),

        "models_evaluated": len(MODELS),

        "initial_training_days": 30,

        "validation_days": 30,

        "testing_days": 30,

        "total_test_predictions": int(
            len(prediction_df)
        ),

        "overall_mae": round(
            overall["MAE"],
            4
        ),

        "overall_rmse": round(
            overall["RMSE"],
            4
        ),

        "overall_wape_pct": (
            round(overall["WAPE"], 2)
            if overall["WAPE"] is not None
            else None
        ),

        "forecast_bias": round(
            overall["Forecast_Bias"],
            4
        ),

        "baseline_mae": round(
            baseline["MAE"],
            4
        ),

        "mae_improvement_pct": (
            round(overall_improvement, 2)
            if overall_improvement is not None
            else None
        ),

        "total_actual_demand": float(
            prediction_df["actual_demand"].sum()
        ),

        "total_predicted_demand": round(
            float(
                prediction_df["predicted_demand"].sum()
            ),
            2
        ),

        "next_30_day_forecast": round(
            float(
                future_df["predicted_demand"].sum()
            ),
            2
        ),

        "best_validation_model": str(
            model_summary.iloc[0]["model"]
        ),

        "selected_models": (
            performance_df["best_model"]
            .value_counts()
            .to_dict()
        ),

        "generated_at": datetime.now(
            timezone.utc
        ).isoformat()
    }

    # ======================================
    # SAVE REPORTS
    # ======================================

    comparison_df.to_csv(
        OUTPUT_DIR / "model_comparison.csv",
        index=False
    )

    performance_df.to_csv(
        OUTPUT_DIR / "product_performance.csv",
        index=False
    )

    prediction_df.to_csv(
        OUTPUT_DIR / "actual_vs_predicted.csv",
        index=False
    )

    future_df.to_csv(
        OUTPUT_DIR / "future_demand_forecast.csv",
        index=False
    )

    model_summary.to_csv(
        OUTPUT_DIR / "model_summary.csv",
        index=False
    )

    with open(
        OUTPUT_DIR / "evaluation_summary.json",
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

    print("FORECAST EVALUATION SUMMARY")

    print("=" * 60)

    print(
        json.dumps(
            summary,
            indent=4
        )
    )

    print("\nMODEL COMPARISON")

    print(
        model_summary.round(3)
        .to_string(index=False)
    )

    print("\nPRODUCT PERFORMANCE")

    print(
        performance_df[
            [
                "product_name",
                "best_model",
                "MAE",
                "RMSE",
                "WAPE"
            ]
        ].round(3).to_string(index=False)
    )

    print("\nForecast evaluation completed!")

    print("Reports saved to:", OUTPUT_DIR)


if __name__ == "__main__":

    run_evaluation()