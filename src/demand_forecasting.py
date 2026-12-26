import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from pathlib import Path
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from sklearn.metrics import mean_absolute_error
from sklearn.metrics import mean_squared_error

ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = ROOT / "data/processed/final_supply_chain.csv"

REPORTS = ROOT / "reports"
FIGURES = REPORTS / "figures"

REPORTS.mkdir(parents=True, exist_ok=True)
FIGURES.mkdir(parents=True, exist_ok=True)


def run_forecasting():

    print("Starting demand forecasting...")

    df = pd.read_csv(DATA_PATH, low_memory=False)

    # Convert order dates

    df["order_date_dateorders"] = pd.to_datetime(
        df["order_date_dateorders"],
        errors="coerce"
    )

    df = df.dropna(
        subset=["order_date_dateorders"]
    )

    # Exclude cancelled shipments

    df = df[
        df["delivery_status"] != "Shipping canceled"
    ]

    # Aggregate monthly demand

    monthly_demand = (
        df.set_index("order_date_dateorders")
        ["order_item_quantity"]
        .resample("MS")
        .sum()
        .astype(float)
    )

    # Exclude boundary months that may be incomplete

    monthly_demand = monthly_demand.iloc[1:-1]

    print("\nHistorical demand:")
    print(monthly_demand.tail())

    # Chronological train-test split

    test_months = 6

    train = monthly_demand.iloc[:-test_months]
    test = monthly_demand.iloc[-test_months:]

    if len(train) < 12:
        raise ValueError(
            "Insufficient historical data for forecasting."
        )

    print("\nTraining months:", len(train))
    print("Testing months:", len(test))

    # Baseline forecast

    baseline = np.repeat(
        train.iloc[-1],
        len(test)
    )

    # Holt-Winters model

    seasonal = "add" if len(train) >= 24 else None

    model = ExponentialSmoothing(
        train,
        trend="add",
        damped_trend=True,
        seasonal=seasonal,
        seasonal_periods=12 if seasonal else None,
        initialization_method="estimated"
    ).fit()

    predictions = model.forecast(len(test)).clip(lower=0)

    # Evaluate both models

    metrics = pd.DataFrame({
        "model": [
            "Naive Baseline",
            "Holt-Winters"
        ],
        "MAE": [
            mean_absolute_error(test, baseline),
            mean_absolute_error(test, predictions)
        ],
        "RMSE": [
            np.sqrt(mean_squared_error(test, baseline)),
            np.sqrt(mean_squared_error(test, predictions))
        ]
    })

    metrics = metrics.sort_values("MAE")

    print("\n--- MODEL EVALUATION ---")
    print(metrics.to_string(index=False))

    best_model = metrics.iloc[0]["model"]

    print("\nBest model:", best_model)

    # Refit selected model using all historical data

    future_dates = pd.date_range(
        start=monthly_demand.index[-1]
        + pd.offsets.MonthBegin(1),
        periods=6,
        freq="MS"
    )

    if best_model == "Holt-Winters":

        final_model = ExponentialSmoothing(
            monthly_demand,
            trend="add",
            damped_trend=True,
            seasonal=seasonal,
            seasonal_periods=12 if seasonal else None,
            initialization_method="estimated"
        ).fit()

        future_values = final_model.forecast(6).values

    else:

        future_values = np.repeat(
            monthly_demand.iloc[-1],
            6
        )

    future = pd.Series(
        np.maximum(future_values, 0),
        index=future_dates
    )

    # Export future forecast

    forecast_df = pd.DataFrame({
        "month": future.index,
        "forecasted_demand": future.round().astype(int).values,
        "model": best_model
    })

    forecast_df.to_csv(
        REPORTS / "demand_forecast.csv",
        index=False
    )

    metrics.to_csv(
        REPORTS / "forecast_model_metrics.csv",
        index=False
    )

    # Historical demand and future forecast chart

    plt.figure(figsize=(14, 6))

    plt.plot(
        monthly_demand.index,
        monthly_demand.values,
        label="Historical Demand",
        color="#2563eb",
        marker="o"
    )

    plt.plot(
        future.index,
        future.values,
        label="Future Forecast",
        color="#dc2626",
        linestyle="--",
        marker="o"
    )

    plt.title("Supply Chain Demand Forecast")
    plt.xlabel("Month")
    plt.ylabel("Units Demanded")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        FIGURES / "08_demand_forecast.png",
        dpi=300
    )

    plt.close()

    # Test-set performance chart

    plt.figure(figsize=(12, 6))

    plt.plot(
        test.index,
        test.values,
        label="Actual Demand",
        marker="o"
    )

    plt.plot(
        test.index,
        predictions.values,
        label="Holt-Winters Prediction",
        marker="o"
    )

    plt.plot(
        test.index,
        baseline,
        label="Naive Baseline",
        linestyle="--"
    )

    plt.title("Forecast Model Evaluation")
    plt.xlabel("Month")
    plt.ylabel("Demand")
    plt.legend()
    plt.tight_layout()

    plt.savefig(
        FIGURES / "09_forecast_evaluation.png",
        dpi=300
    )

    plt.close()

    print("\n--- FUTURE DEMAND FORECAST ---")
    print(forecast_df.to_string(index=False))

    print("\nDemand forecasting completed successfully!")


if __name__ == "__main__":
    run_forecasting()