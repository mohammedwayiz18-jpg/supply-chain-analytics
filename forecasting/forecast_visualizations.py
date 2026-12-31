import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from pathlib import Path


# ==========================================
# PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

REPORT_DIR = BASE_DIR / "reports" / "forecasting"

CHART_DIR = REPORT_DIR / "charts"

CHART_DIR.mkdir(parents=True, exist_ok=True)

DATA_DIR = BASE_DIR / "data" / "processed"


# ==========================================
# CHART FORMATTING
# ==========================================

def save_chart(fig, filename):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0F172A",
        plot_bgcolor="#111827",
        font_color="#E2E8F0",
        title_font_size=22,
        height=600,
        hovermode="closest",
        margin=dict(
            l=60,
            r=40,
            t=90,
            b=70
        )
    )

    fig.write_html(
        str(CHART_DIR / filename),
        include_plotlyjs=True
    )

    print("Created:", filename)


# ==========================================
# LOAD DATA
# ==========================================

def generate_charts():

    print("Loading forecasting reports...")

    historical = pd.read_csv(
        DATA_DIR / "daily_demand.csv",
        parse_dates=["order_date"]
    )

    forecast = pd.read_csv(
        REPORT_DIR / "demand_forecast.csv",
        parse_dates=["forecast_date"]
    )

    performance = pd.read_csv(
        REPORT_DIR / "forecast_performance.csv"
    )

    comparison = pd.read_csv(
        REPORT_DIR / "model_comparison.csv"
    )

    backtests = pd.read_csv(
        REPORT_DIR / "historical_backtests.csv"
    )

    # ======================================
    # 1. HISTORICAL DEMAND TREND
    # ======================================

    monthly = (
        historical.set_index("order_date")
        ["daily_demand"]
        .resample("MS")
        .sum()
        .reset_index()
    )

    fig = px.area(
        monthly,
        x="order_date",
        y="daily_demand",
        title="Historical Monthly Demand Trend",
        labels={
            "order_date": "Month",
            "daily_demand": "Units Ordered"
        },
        color_discrete_sequence=["#38BDF8"]
    )

    save_chart(
        fig,
        "01_historical_demand.html"
    )

    # ======================================
    # 2. ACTUAL VS FORECAST DEMAND
    # ======================================

    if not forecast.empty:

        eligible_ids = forecast["product_id"].unique()

        actual = historical[
            historical["product_id"].isin(eligible_ids)
        ]

        actual = (
            actual.groupby("order_date")
            ["daily_demand"]
            .sum()
        )

        end_date = historical["order_date"].max()

        dates = pd.date_range(
            end=end_date,
            periods=60,
            freq="D"
        )

        actual = actual.reindex(
            dates,
            fill_value=0
        )

        future = (
            forecast.groupby("forecast_date")
            ["predicted_demand"]
            .sum()
            .reset_index()
        )

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=actual.index,
                y=actual.values,
                name="Recorded Demand",
                mode="lines",
                line=dict(
                    color="#38BDF8",
                    width=3
                )
            )
        )

        fig.add_trace(
            go.Scatter(
                x=future["forecast_date"],
                y=future["predicted_demand"],
                name="Forecast Demand",
                mode="lines",
                line=dict(
                    color="#F59E0B",
                    width=3,
                    dash="dash"
                )
            )
        )

        fig.update_layout(
            title="Recorded and Forecast Demand — Eligible Products",
            xaxis_title="Date",
            yaxis_title="Demand (Units)"
        )

        save_chart(
            fig,
            "02_actual_vs_forecast.html"
        )

    # ======================================
    # 3. TOP 10 FORECASTED PRODUCTS
    # ======================================

    if not performance.empty:

        top_products = (
            performance.nlargest(
                10,
                "forecast_30_days"
            )
            .sort_values("forecast_30_days")
        )

        fig = px.bar(
            top_products,
            x="forecast_30_days",
            y="product_name",
            orientation="h",
            color="forecast_30_days",
            color_continuous_scale="Blues",
            title="Top 10 Products by Forecast Demand",
            labels={
                "forecast_30_days": "30-Day Demand",
                "product_name": "Product"
            }
        )

        save_chart(
            fig,
            "03_top_products.html"
        )

        # ==================================
        # 4. FORECAST HORIZON COMPARISON
        # ==================================

        fig = go.Figure()

        for column, label, color in [

            ("forecast_7_days", "7 Days", "#22C55E"),

            ("forecast_14_days", "14 Days", "#38BDF8"),

            ("forecast_30_days", "30 Days", "#F59E0B")

        ]:

            fig.add_trace(
                go.Bar(
                    x=top_products["product_name"],
                    y=top_products[column],
                    name=label,
                    marker_color=color
                )
            )

        fig.update_layout(
            title="Cumulative Demand Forecast Comparison",
            barmode="group",
            xaxis_title="Product",
            yaxis_title="Forecast Units"
        )

        save_chart(
            fig,
            "04_forecast_comparison.html"
        )

    # ======================================
    # 5. MODEL PERFORMANCE COMPARISON
    # ======================================

    if not comparison.empty:

        historical_models = comparison[
            comparison["scope"].isin(
                ["Historical", "first_120_days"]
            )
        ]

        if not historical_models.empty:

            model_summary = (
                historical_models.groupby("model")
                [["MAE", "RMSE"]]
                .mean()
                .reset_index()
            )

            fig = px.bar(
                model_summary,
                x="model",
                y=["MAE", "RMSE"],
                barmode="group",
                title="Historical Validation Error by Model",
                color_discrete_sequence=[
                    "#38BDF8",
                    "#F59E0B"
                ],
                labels={
                    "model": "Forecasting Model",
                    "value": "Average Error in Units",
                    "variable": "Metric"
                }
            )

            save_chart(
                fig,
                "05_model_comparison.html"
            )

    # ======================================
    # 6. FORECAST ERROR ANALYSIS
    # ======================================

    if not backtests.empty:

        errors = (
            backtests.dropna(subset=["MAE"])
            .nlargest(15, "MAE")
            .sort_values("MAE")
        )

        if not errors.empty:

            fig = px.bar(
                errors,
                x="MAE",
                y="product_name",
                orientation="h",
                color="MAE",
                color_continuous_scale="Reds",
                title="Products With Highest Historical Test Error",
                hover_data=["RMSE", "best_model"],
                labels={
                    "MAE": "Mean Absolute Error (Units)",
                    "product_name": "Product"
                }
            )

            save_chart(
                fig,
                "06_forecast_errors.html"
            )

    if forecast.empty:

        print(
            "WARNING: No eligible forecast products. "
            "Forecast-specific charts were skipped."
        )

    print("\nVisualization generation completed.")
    print("Charts saved to:", CHART_DIR)


if __name__ == "__main__":

    generate_charts()