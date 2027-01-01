"""
SUPPLY CHAIN INTELLIGENCE SYSTEM
Forecast Model Performance Dashboard
"""

import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from pathlib import Path


# ==========================================
# PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

REPORT_DIR = (
    BASE_DIR
    / "reports"
    / "forecast_evaluation"
)


# ==========================================
# CHART FORMATTING
# ==========================================

def show_chart(fig, key, height=420):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111827",
        plot_bgcolor="#111827",
        font_color="#E2E8F0",
        height=height,
        title_font_size=17,
        legend_title_text="",
        margin=dict(
            l=30,
            r=30,
            t=65,
            b=40
        )
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        key=key
    )


# ==========================================
# LOAD FORECAST REPORTS
# ==========================================

def load_reports():

    performance = pd.read_csv(
        REPORT_DIR / "product_performance.csv"
    )

    comparison = pd.read_csv(
        REPORT_DIR / "model_comparison.csv"
    )

    predictions = pd.read_csv(
        REPORT_DIR / "actual_vs_predicted.csv",
        parse_dates=["order_date"]
    )

    if any(
        df.empty for df in [
            performance,
            comparison,
            predictions
        ]
    ):

        raise ValueError(
            "One or more evaluation reports are empty."
        )

    predictions["forecast_error"] = (
        predictions["predicted_demand"]
        - predictions["actual_demand"]
    )

    predictions["baseline_error"] = (
        predictions["baseline_demand"]
        - predictions["actual_demand"]
    )

    return performance, comparison, predictions


# ==========================================
# PERFORMANCE METRICS
# ==========================================

def calculate_metrics(predictions):

    errors = predictions["forecast_error"]

    baseline_errors = predictions["baseline_error"]

    actual_total = predictions[
        "actual_demand"
    ].sum()

    mae = errors.abs().mean()

    rmse = np.sqrt(
        (errors ** 2).mean()
    )

    wape = (
        errors.abs().sum()
        / actual_total * 100
        if actual_total > 0
        else None
    )

    bias = errors.mean()

    baseline_mae = baseline_errors.abs().mean()

    improvement = (
        (baseline_mae - mae)
        / baseline_mae * 100
        if baseline_mae > 0
        else None
    )

    return {
        "mae": mae,
        "rmse": rmse,
        "wape": wape,
        "bias": bias,
        "baseline_mae": baseline_mae,
        "improvement": improvement
    }


# ==========================================
# EXECUTIVE KPI CARDS
# ==========================================

def render_kpis(predictions, comparison):

    metrics = calculate_metrics(predictions)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Products Evaluated",
        predictions["product_id"].nunique()
    )

    c2.metric(
        "Models Evaluated",
        comparison["model"].nunique()
    )

    c3.metric(
        "Test Predictions",
        len(predictions)
    )

    c4.metric(
        "MAE Improvement",
        f"{metrics['improvement']:.2f}%"
        if metrics["improvement"] is not None
        else "N/A"
    )

    c5, c6, c7, c8 = st.columns(4)

    c5.metric(
        "Mean Absolute Error",
        f"{metrics['mae']:.3f}"
    )

    c6.metric(
        "RMSE",
        f"{metrics['rmse']:.4f}"
    )

    c7.metric(
        "WAPE",
        f"{metrics['wape']:.2f}%"
        if metrics["wape"] is not None
        else "N/A"
    )

    c8.metric(
        "Forecast Bias",
        f"{metrics['bias']:.4f}"
    )

    st.caption(
        f"Naive baseline MAE: "
        f"{metrics['baseline_mae']:.4f} units. "
        "Negative bias indicates underforecasting."
    )


# ==========================================
# MODEL COMPARISON
# ==========================================

def render_model_comparison(comparison):

    st.subheader("Forecasting Model Comparison")

    summary = (

        comparison.groupby(
            "model",
            as_index=False
        )
        .agg(
            MAE=("MAE", "mean"),
            RMSE=("RMSE", "mean"),
            WAPE=("WAPE", "mean"),
            Bias=("Forecast_Bias", "mean")
        )
        .sort_values("MAE")
    )

    best_model = summary.iloc[0]["model"]

    st.success(
        f"Best model by average validation MAE: "
        f"{best_model}"
    )

    left, right = st.columns(2)

    with left:

        fig = px.bar(
            summary,
            x="model",
            y=["MAE", "RMSE"],
            barmode="group",
            color_discrete_sequence=[
                "#38BDF8",
                "#F59E0B"
            ],
            title="Validation MAE and RMSE",
            labels={
                "model": "Model",
                "value": "Average Error"
            }
        )

        show_chart(
            fig,
            "performance_model_errors"
        )

    with right:

        fig = px.bar(
            summary.sort_values("WAPE"),
            x="WAPE",
            y="model",
            orientation="h",
            color="WAPE",
            color_continuous_scale="RdYlGn_r",
            title="Average Product Validation WAPE",
            labels={
                "WAPE": "Error (%)",
                "model": "Model"
            }
        )

        show_chart(
            fig,
            "performance_model_wape"
        )

    st.dataframe(
        summary.round(3),
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# MODEL SELECTION DISTRIBUTION
# ==========================================

def render_model_selection(performance):

    st.subheader("Model Selection Intelligence")

    selected = (
        performance.groupby("best_model")
        .size()
        .reset_index(name="products")
    )

    left, right = st.columns(2)

    with left:

        fig = px.pie(
            selected,
            names="best_model",
            values="products",
            hole=0.60,
            color_discrete_sequence=[
                "#38BDF8",
                "#22C55E",
                "#F59E0B",
                "#A855F7",
                "#EF4444"
            ],
            title="Selected Model Distribution"
        )

        fig.update_traces(
            textinfo="percent+value"
        )

        show_chart(
            fig,
            "performance_model_distribution"
        )

    with right:

        fig = px.bar(
            performance.sort_values("MAE"),
            x="MAE",
            y="product_name",
            orientation="h",
            color="best_model",
            title="Product Test Error by Selected Model",
            labels={
                "product_name": "Product",
                "MAE": "Mean Absolute Error"
            }
        )

        show_chart(
            fig,
            "performance_product_model"
        )


# ==========================================
# ACTUAL VS PREDICTED TREND
# ==========================================

def render_prediction_trend(predictions):

    st.subheader("Actual vs Predicted Demand")

    daily = (
        predictions.groupby(
            "order_date",
            as_index=False
        )
        .agg(
            actual_demand=(
                "actual_demand",
                "sum"
            ),
            predicted_demand=(
                "predicted_demand",
                "sum"
            ),
            baseline_demand=(
                "baseline_demand",
                "sum"
            )
        )
        .sort_values("order_date")
    )

    fig = go.Figure()

    for column, label, color in [

        (
            "actual_demand",
            "Actual Demand",
            "#22C55E"
        ),

        (
            "predicted_demand",
            "Selected Models",
            "#38BDF8"
        ),

        (
            "baseline_demand",
            "Naive Baseline",
            "#F59E0B"
        )
    ]:

        fig.add_trace(
            go.Scatter(
                x=daily["order_date"],
                y=daily[column],
                mode="lines+markers",
                name=label,
                line=dict(
                    color=color,
                    width=3
                )
            )
        )

    fig.update_layout(
        title="Independent 30-Day Test Period",
        xaxis_title="Date",
        yaxis_title="Demand Units",
        hovermode="x unified"
    )

    show_chart(
        fig,
        "performance_prediction_trend",
        480
    )


# ==========================================
# ERROR DISTRIBUTION
# ==========================================

def render_error_analysis(predictions):

    st.subheader("Forecast Error Analysis")

    left, right = st.columns(2)

    with left:

        fig = px.histogram(
            predictions,
            x="forecast_error",
            nbins=25,
            color_discrete_sequence=["#38BDF8"],
            title="Forecast Error Distribution",
            labels={
                "forecast_error": "Predicted − Actual"
            }
        )

        fig.add_vline(
            x=0,
            line_dash="dash",
            line_color="#22C55E"
        )

        show_chart(
            fig,
            "performance_error_histogram"
        )

    with right:

        fig = px.scatter(
            predictions,
            x="actual_demand",
            y="predicted_demand",
            color="product_name",
            title="Actual vs Predicted Units",
            labels={
                "actual_demand": "Actual Units",
                "predicted_demand": "Predicted Units"
            }
        )

        maximum = max(
            predictions["actual_demand"].max(),
            predictions["predicted_demand"].max()
        )

        fig.add_shape(
            type="line",
            x0=0,
            y0=0,
            x1=maximum,
            y1=maximum,
            line=dict(
                color="#22C55E",
                dash="dash"
            )
        )

        show_chart(
            fig,
            "performance_prediction_scatter"
        )

    st.caption(
        "The diagonal reference line represents "
        "perfect predictions."
    )


# ==========================================
# PRODUCT FORECAST BIAS
# ==========================================

def render_bias_analysis(performance):

    st.subheader("Product Forecast Bias")

    bias = performance.copy()

    bias["bias_type"] = np.select(
        [
            bias["Forecast_Bias"] < 0,
            bias["Forecast_Bias"] > 0
        ],
        [
            "Underforecast",
            "Overforecast"
        ],
        default="Balanced"
    )

    fig = px.bar(
        bias.sort_values("Forecast_Bias"),
        x="Forecast_Bias",
        y="product_name",
        orientation="h",
        color="bias_type",
        color_discrete_map={
            "Underforecast": "#EF4444",
            "Overforecast": "#F59E0B",
            "Balanced": "#22C55E"
        },
        title="Average Daily Forecast Bias by Product",
        labels={
            "Forecast_Bias": "Bias in Units",
            "product_name": "Product"
        }
    )

    fig.add_vline(
        x=0,
        line_dash="dash"
    )

    show_chart(
        fig,
        "performance_bias_chart"
    )


# ==========================================
# BASELINE IMPROVEMENT
# ==========================================

def render_baseline_comparison(performance):

    st.subheader("Forecast Improvement vs Naive Baseline")

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=performance["product_name"],
            y=performance["baseline_mae"],
            name="Baseline MAE",
            marker_color="#64748B"
        )
    )

    fig.add_trace(
        go.Bar(
            x=performance["product_name"],
            y=performance["MAE"],
            name="Selected Model MAE",
            marker_color="#38BDF8"
        )
    )

    fig.update_layout(
        title="Baseline vs Selected Model Test Error",
        barmode="group",
        yaxis_title="Mean Absolute Error"
    )

    show_chart(
        fig,
        "performance_baseline_comparison"
    )


# ==========================================
# AUTOMATED PERFORMANCE INSIGHTS
# ==========================================

def render_insights(performance, predictions):

    st.subheader("Automated Model Insights")

    metrics = calculate_metrics(predictions)

    improvement = metrics["improvement"]

    if improvement is not None:

        if improvement > 0:

            st.success(
                f"Selected models reduced MAE by "
                f"{improvement:.2f}% compared with "
                "the naive baseline."
            )

        elif improvement < 0:

            st.warning(
                f"Selected models increased MAE by "
                f"{abs(improvement):.2f}% compared "
                "with the naive baseline."
            )

        else:

            st.info(
                "Selected models matched baseline MAE."
            )

    actual = predictions[
        "actual_demand"
    ].sum()

    predicted = predictions[
        "predicted_demand"
    ].sum()

    difference = predicted - actual

    if difference < 0:

        st.warning(
            f"Aggregate underforecasting of "
            f"{abs(difference):,.1f} units detected."
        )

    elif difference > 0:

        st.info(
            f"Aggregate overforecasting of "
            f"{difference:,.1f} units detected."
        )

    valid = performance.dropna(
        subset=["WAPE"]
    )

    if not valid.empty:

        best = valid.loc[
            valid["WAPE"].idxmin()
        ]

        worst = valid.loc[
            valid["WAPE"].idxmax()
        ]

        st.success(
            f"Lowest product WAPE: "
            f"{best['product_name']} "
            f"({best['WAPE']:.2f}%)."
        )

        st.warning(
            f"Highest product WAPE: "
            f"{worst['product_name']} "
            f"({worst['WAPE']:.2f}%)."
        )


# ==========================================
# PERFORMANCE REPORTS
# ==========================================

def render_reports(performance, predictions):

    st.subheader("Detailed Model Performance Report")

    st.dataframe(
        performance.round(4),
        use_container_width=True,
        hide_index=True
    )

    left, right = st.columns(2)

    with left:

        st.download_button(
            "Download Model Performance",
            data=performance.to_csv(index=False),
            file_name="model_performance.csv",
            mime="text/csv",
            key="performance_download_models"
        )

    with right:

        st.download_button(
            "Download Test Predictions",
            data=predictions.to_csv(index=False),
            file_name="test_predictions.csv",
            mime="text/csv",
            key="performance_download_predictions"
        )


# ==========================================
# MAIN DASHBOARD
# ==========================================

def render_forecast_performance():

    st.header("Forecast Model Performance")

    st.caption(
        "Model Evaluation | Forecast Accuracy | "
        "Error Analysis | Statistical Intelligence"
    )

    st.info(
        "Synthetic demand evaluation using 30 days "
        "of initial training, 30 days of validation "
        "and 30 days of independent testing."
    )

    try:

        performance, comparison, predictions = (
            load_reports()
        )

    except (FileNotFoundError, ValueError) as error:

        st.error(
            "Unable to load forecast evaluation reports."
        )

        st.code(str(error))

        return

    products = sorted(
        performance["product_name"]
        .dropna()
        .unique()
    )

    selected = st.multiselect(
        "Select Products",
        options=products,
        default=products,
        key="performance_product_filter"
    )

    if not selected:

        st.warning(
            "Select at least one product."
        )

        return

    performance = performance[
        performance["product_name"].isin(selected)
    ]

    comparison = comparison[
        comparison["product_name"].isin(selected)
    ]

    predictions = predictions[
        predictions["product_name"].isin(selected)
    ]

    if any(
        df.empty for df in [
            performance,
            comparison,
            predictions
        ]
    ):

        st.warning("No matching evaluation data.")

        return

    render_kpis(predictions, comparison)

    st.divider()

    render_model_comparison(comparison)

    st.divider()

    render_model_selection(performance)

    st.divider()

    render_prediction_trend(predictions)

    st.divider()

    render_error_analysis(predictions)

    st.divider()

    render_bias_analysis(performance)

    st.divider()

    render_baseline_comparison(performance)

    st.divider()

    render_insights(
        performance,
        predictions
    )

    st.divider()

    render_reports(
        performance,
        predictions
    )

    with st.expander("Understanding Evaluation Metrics"):

        st.markdown("""
        **MAE**

        Average absolute prediction error in units.

        **RMSE**

        Prediction error with greater weight on
        large mistakes.

        **WAPE**

        Total absolute error divided by total
        actual demand, expressed as a percentage.

        **Forecast Bias**

        Average predicted demand minus actual demand.

        **MAE Improvement**

        Percentage reduction in MAE compared
        with the naive forecasting benchmark.
        """)

    st.caption(
        "Forecast Model Performance | "
        "Synthetic Simulation | "
        "Historical Test Evaluation"
    )


if __name__ == "__main__":

    st.set_page_config(
        page_title="Forecast Model Performance",
        page_icon="📊",
        layout="wide"
    )

    render_forecast_performance()