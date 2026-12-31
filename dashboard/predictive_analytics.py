
"""
REAL-TIME SUPPLY CHAIN INTELLIGENCE SYSTEM
Predictive Shipment Intelligence Dashboard
Version 2.0
"""

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from sqlalchemy import text
from api.database import engine


# =====================================================
# PROJECT CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_DIR = BASE_DIR / "models"
REPORT_DIR = BASE_DIR / "reports" / "ml"

RISK_COLORS = {
    "Low": "#22C55E",
    "Medium": "#F59E0B",
    "High": "#EF4444",
    "Unscored": "#64748B"
}


# =====================================================
# DATABASE CONNECTION
# =====================================================

def load_data(query):

    with engine.connect() as connection:

        return pd.read_sql(
            text(query),
            connection
        )


# =====================================================
# CHART FORMATTING
# =====================================================

def format_chart(fig, height=380):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111827",
        plot_bgcolor="#111827",
        font_color="#E2E8F0",
        height=height,
        title_font_size=17,
        legend_title_text="",
        margin=dict(
            l=25,
            r=25,
            t=60,
            b=30
        )
    )

    return fig


def show_chart(fig, key, height=380):

    st.plotly_chart(
        format_chart(fig, height),
        use_container_width=True,
        key=key
    )


# =====================================================
# SAFE METRIC FORMATTING
# =====================================================

def format_percentage(value):

    if pd.isna(value):

        return "N/A"

    return f"{float(value):.2f}%"


# =====================================================
# MODEL METADATA
# =====================================================

def load_metadata():

    path = MODEL_DIR / "model_metadata.json"

    if not path.exists():

        return None

    try:

        with open(
            path,
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)

    except (OSError, ValueError):

        return None


# =====================================================
# EXECUTIVE PREDICTION KPIs
# =====================================================

def render_prediction_kpis(kpi):

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Shipments",
        f"{int(kpi['total_shipments']):,}"
    )

    c2.metric(
        "Predicted Shipments",
        f"{int(kpi['predicted_shipments']):,}"
    )

    c3.metric(
        "High Risk Shipments",
        int(kpi["high_risk_shipments"])
    )

    c4.metric(
        "Medium Risk Shipments",
        int(kpi["medium_risk_shipments"])
    )

    c5, c6, c7, c8 = st.columns(4)

    c5.metric(
        "Low Risk Shipments",
        int(kpi["low_risk_shipments"])
    )

    c6.metric(
        "Unscored Shipments",
        int(kpi["unscored_shipments"])
    )

    c7.metric(
        "Prediction Coverage",
        format_percentage(
            kpi["prediction_coverage"]
        )
    )

    c8.metric(
        "High Risk Rate",
        format_percentage(
            kpi["high_risk_rate"]
        )
        if kpi["predicted_shipments"] > 0
        else "N/A"
    )

    st.caption(
        "High-risk rate is calculated using scored "
        "shipments only. Unscored shipments are "
        "not classified as low risk."
    )


# =====================================================
# RISK DISTRIBUTION
# =====================================================

def render_risk_distribution(kpi):

    st.subheader("Delivery Risk Distribution")

    distribution = pd.DataFrame({

        "Risk Level": [
            "Low",
            "Medium",
            "High",
            "Unscored"
        ],

        "Shipments": [
            int(kpi["low_risk_shipments"]),
            int(kpi["medium_risk_shipments"]),
            int(kpi["high_risk_shipments"]),
            int(kpi["unscored_shipments"])
        ]
    })

    left, right = st.columns(2)

    with left:

        fig = px.pie(
            distribution,
            names="Risk Level",
            values="Shipments",
            color="Risk Level",
            color_discrete_map=RISK_COLORS,
            hole=0.60,
            title="Shipment Risk Classification"
        )

        fig.update_traces(
            textposition="inside",
            textinfo="percent+label"
        )

        show_chart(
            fig,
            "ml_risk_distribution"
        )

    with right:

        if kpi["predicted_shipments"] == 0:

            st.info(
                "No supported ML predictions "
                "are available yet."
            )

        else:

            average_risk = float(
                kpi["average_risk_percentage"]
            )

            fig = go.Figure(
                go.Indicator(

                    mode="gauge+number",

                    value=average_risk,

                    number={
                        "suffix": "%",
                        "valueformat": ".2f"
                    },

                    title={
                        "text": "Average Estimated Risk"
                    },

                    gauge={

                        "axis": {
                            "range": [0, 100]
                        },

                        "bar": {
                            "color": "#38BDF8"
                        },

                        "steps": [
                            {
                                "range": [0, 40],
                                "color": "#14532D"
                            },
                            {
                                "range": [40, 70],
                                "color": "#92400E"
                            },
                            {
                                "range": [70, 100],
                                "color": "#7F1D1D"
                            }
                        ],

                        "threshold": {
                            "line": {
                                "color": "#EF4444",
                                "width": 4
                            },
                            "value": 70
                        }
                    }
                )
            )

            show_chart(
                fig,
                "ml_average_risk"
            )


# =====================================================
# SHIPPING MODE RISK ANALYTICS
# =====================================================

def render_shipping_risk(shipping):

    st.subheader("Shipping Mode Risk Intelligence")

    if shipping.empty:

        st.info(
            "No shipping mode data available."
        )

        return

    scored = shipping.dropna(
        subset=["average_risk_percentage"]
    )

    left, right = st.columns(2)

    with left:

        if scored.empty:

            st.info(
                "No scored shipments available "
                "for risk comparison."
            )

        else:

            fig = px.bar(
                scored.sort_values(
                    "average_risk_percentage",
                    ascending=False
                ),
                x="shipping_mode",
                y="average_risk_percentage",
                color="average_risk_percentage",
                color_continuous_scale=[
                    "#22C55E",
                    "#F59E0B",
                    "#EF4444"
                ],
                range_color=[0, 100],
                title="Average Risk by Shipping Mode",
                hover_data=[
                    "predicted_shipments"
                ]
            )

            fig.update_layout(
                xaxis_title="Shipping Mode",
                yaxis_title="Estimated Risk (%)",
                yaxis_range=[0, 100]
            )

            show_chart(
                fig,
                "ml_shipping_average"
            )

    with right:

        fig = go.Figure()

        fig.add_trace(
            go.Bar(
                x=shipping["shipping_mode"],
                y=shipping["total_shipments"],
                name="Total Shipments",
                marker_color="#38BDF8"
            )
        )

        fig.add_trace(
            go.Bar(
                x=shipping["shipping_mode"],
                y=shipping["high_risk_shipments"],
                name="High Risk",
                marker_color="#EF4444"
            )
        )

        fig.add_trace(
            go.Bar(
                x=shipping["shipping_mode"],
                y=shipping["unscored_shipments"],
                name="Unscored",
                marker_color="#64748B"
            )
        )

        fig.update_layout(
            title="Shipment Volume and Risk",
            barmode="group",
            yaxis_title="Shipments"
        )

        show_chart(
            fig,
            "ml_shipping_volume"
        )

    st.dataframe(
        shipping,
        use_container_width=True,
        hide_index=True
    )


# =====================================================
# GLOBAL DELIVERY RISK MAP
# =====================================================

def render_regional_risk(regions):

    st.subheader("Global Delivery Risk Intelligence")

    if regions.empty:

        st.info(
            "No regional shipment records available."
        )

        return

    scored = regions[
        regions["predicted_shipments"] > 0
    ].copy()

    if not scored.empty:

        scored["weighted_risk"] = (
            scored["average_risk_percentage"]
            * scored["predicted_shipments"]
        )

        countries = scored.groupby(
            "country",
            as_index=False
        ).agg({

            "weighted_risk": "sum",

            "predicted_shipments": "sum",

            "high_risk_shipments": "sum"
        })

        countries["average_risk_percentage"] = (
            countries["weighted_risk"]
            / countries["predicted_shipments"]
        )

        fig = px.choropleth(
            countries,
            locations="country",
            locationmode="country names",
            color="average_risk_percentage",
            range_color=[0, 100],
            color_continuous_scale=[
                "#22C55E",
                "#F59E0B",
                "#EF4444"
            ],
            hover_name="country",
            hover_data=[
                "predicted_shipments",
                "high_risk_shipments"
            ],
            title="Global Estimated Delivery Risk"
        )

        fig.update_geos(
            bgcolor="#111827",
            showframe=False
        )

        show_chart(
            fig,
            "ml_global_risk_map",
            height=500
        )

    else:

        st.info(
            "The risk map requires scored shipments."
        )

    st.caption(
        "Geographic differences reflect the "
        "distribution of model inputs. Geography "
        "itself is not a model feature."
    )

    st.dataframe(
        regions,
        use_container_width=True,
        hide_index=True
    )


# =====================================================
# HIGH-RISK SHIPMENT REGISTER
# =====================================================

def render_high_risk_shipments(high_risk):

    st.subheader("Priority Shipment Risk Register")

    if high_risk.empty:

        st.info(
            "No active high-risk shipments "
            "are currently recorded."
        )

        return

    st.warning(
        f"{len(high_risk)} active high-risk "
        "shipments require review."
    )

    for _, row in high_risk.head(5).iterrows():

        st.error(
            f"{row['product_name']} | "
            f"{row['shipping_mode']} | "
            f"Estimated risk: "
            f"{row['risk_percentage']:.2f}%"
        )

    st.dataframe(
        high_risk,
        use_container_width=True,
        hide_index=True,
        column_config={

            "risk_percentage":
                st.column_config.ProgressColumn(
                    "Estimated Delivery Risk",
                    min_value=0,
                    max_value=100,
                    format="%.2f%%"
                ),

            "scheduled_delivery":
                st.column_config.DatetimeColumn(
                    "Scheduled Delivery",
                    format="YYYY-MM-DD HH:mm"
                )
        }
    )

    st.download_button(
        "Download High-Risk Shipment Report",
        data=high_risk.to_csv(index=False),
        file_name="high_risk_shipments.csv",
        mime="text/csv",
        key="ml_high_risk_download"
    )


# =====================================================
# SHIPMENT PREDICTION REGISTER
# =====================================================

def render_shipment_register(shipments):

    st.subheader("Live Shipment Prediction Register")

    if shipments.empty:

        st.info(
            "Waiting for shipment records."
        )

        return

    left, right = st.columns(2)

    with left:

        risk_filter = st.multiselect(
            "Filter Risk Level",
            options=[
                "Low",
                "Medium",
                "High",
                "Unscored"
            ],
            default=[
                "Low",
                "Medium",
                "High",
                "Unscored"
            ],
            key="ml_risk_filter"
        )

    with right:

        shipping_modes = sorted(
            shipments["shipping_mode"]
            .dropna()
            .unique()
            .tolist()
        )

        mode_filter = st.multiselect(
            "Filter Shipping Mode",
            options=shipping_modes,
            default=shipping_modes,
            key="ml_mode_filter"
        )

    filtered = shipments[
        shipments["risk_level"].isin(
            risk_filter
        )
        & shipments["shipping_mode"].isin(
            mode_filter
        )
    ]

    st.caption(
        f"Showing {len(filtered):,} of "
        f"{len(shipments):,} recent shipments."
    )

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True,
        column_config={

            "risk_percentage":
                st.column_config.ProgressColumn(
                    "Estimated Risk",
                    min_value=0,
                    max_value=100,
                    format="%.2f%%"
                )
        }
    )

    st.download_button(
        "Download Filtered Shipment Predictions",
        data=filtered.to_csv(index=False),
        file_name="shipment_predictions.csv",
        mime="text/csv",
        key="ml_prediction_download"
    )


# =====================================================
# MODEL PERFORMANCE REPORT
# =====================================================

def render_model_performance():

    st.subheader("Machine Learning Model Performance")

    metadata = load_metadata()

    if metadata is None:

        st.warning(
            "Model metadata is unavailable. "
            "Run the model training pipeline."
        )

        return

    metrics = metadata.get(
        "test_metrics",
        {}
    )

    st.info(
        f"Selected Model: "
        f"{metadata.get('model_name', 'Unknown')} | "
        f"Version: "
        f"{metadata.get('model_version', 'Unknown')}"
    )

    metric_columns = st.columns(5)

    metric_names = [
        ("Accuracy", "accuracy"),
        ("Precision", "precision"),
        ("Recall", "recall"),
        ("F1 Score", "f1_score"),
        ("ROC-AUC", "roc_auc")
    ]

    for column, (label, key) in zip(
        metric_columns,
        metric_names
    ):

        value = metrics.get(key)

        column.metric(
            label,
            f"{float(value):.2%}"
            if value is not None
            else "N/A"
        )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Training Rows",
        f"{metadata.get('training_rows', 0):,}"
    )

    c2.metric(
        "Validation Rows",
        f"{metadata.get('validation_rows', 0):,}"
    )

    c3.metric(
        "Test Rows",
        f"{metadata.get('test_rows', 0):,}"
    )

    brier = metrics.get("brier_score")

    c4.metric(
        "Brier Score",
        f"{float(brier):.4f}"
        if brier is not None
        else "N/A"
    )

    st.caption(
        "These metrics are from historical held-out "
        "test data, not measured live prediction accuracy."
    )

    st.divider()

    # Historical model comparison

    comparison_path = (
        REPORT_DIR / "model_comparison.csv"
    )

    if comparison_path.exists():

        comparison = pd.read_csv(
            comparison_path
        )

        st.subheader("Validation Model Comparison")

        st.dataframe(
            comparison,
            use_container_width=True,
            hide_index=True
        )

    # Generated ML evaluation reports

    st.subheader("Model Evaluation Visualizations")

    reports = [

        (
            "Model Comparison",
            "model_comparison.png"
        ),

        (
            "Confusion Matrix",
            "confusion_matrix.png"
        ),

        (
            "ROC Curve",
            "roc_curve.png"
        ),

        (
            "Feature Importance",
            "feature_importance.png"
        )
    ]

    columns = st.columns(2)

    for index, (title, filename) in enumerate(
        reports
    ):

        path = REPORT_DIR / filename

        with columns[index % 2]:

            if path.exists():

                st.markdown(f"**{title}**")

                st.image(
                    str(path),
                    use_container_width=True
                )

    # Model documentation

    with st.expander(
        "Model Architecture and Limitations"
    ):

        st.write(
            "Evaluation Method:",
            metadata.get(
                "evaluation_method",
                "Not available"
            )
        )

        st.write(
            "Prediction Unit:",
            metadata.get(
                "prediction_unit",
                "Order item"
            )
        )

        st.write(
            "Input Features:",
            metadata.get(
                "features",
                []
            )
        )

        st.markdown("""
        - Historical DataCo training dataset.
        - Chronological order-grouped evaluation.
        - Synthetic live transactions.
        - Unseen categories are left unscored.
        - Risk thresholds are provisional.
        - Live model accuracy is not established.
        - Predictions support human review.
        """)


# =====================================================
# MAIN PREDICTIVE ANALYTICS PAGE
# =====================================================

def render_predictive_analytics():

    st.header(
        "Predictive Shipment Intelligence"
    )

    st.caption(
        "Machine Learning | Delivery Risk Analytics | "
        "Predictive Operational Monitoring"
    )

    st.info(
        "Demonstration environment using synthetic "
        "live transactions and a historical ML model."
    )

    try:

        kpis = load_data("""
            SELECT *
            FROM realtime.vw_shipment_risk_kpis
        """)

        shipping = load_data("""
            SELECT *
            FROM realtime.vw_shipping_risk
            ORDER BY total_shipments DESC
        """)

        regions = load_data("""
            SELECT *
            FROM realtime.vw_regional_risk
            ORDER BY total_shipments DESC
        """)

        high_risk = load_data("""
            SELECT *
            FROM realtime.vw_high_risk_shipments
            ORDER BY delivery_risk_score DESC
        """)

        shipments = load_data("""
            SELECT *
            FROM realtime.vw_shipment_risk
            ORDER BY created_at DESC
            LIMIT 500
        """)

    except Exception as error:

        st.error(
            "Unable to load shipment analytics."
        )

        st.caption(
            f"Error type: {type(error).__name__}"
        )

        st.info(
            "Verify that shipment_analytics.sql "
            "was executed successfully in Neon."
        )

        return

    if kpis.empty:

        st.warning(
            "Shipment KPI view returned no results."
        )

        return

    kpi = kpis.iloc[0]

    render_prediction_kpis(kpi)

    if kpi["total_shipments"] == 0:

        st.warning(
            "No shipment records are available. "
            "Start realtime.shipment_processor."
        )

    elif kpi["predicted_shipments"] == 0:

        st.warning(
            "Shipments exist, but none have supported "
            "prediction scores. Check the model's "
            "training categories and live product catalog."
        )

    elif kpi["unscored_shipments"] > 0:

        st.warning(
            f"{int(kpi['unscored_shipments'])} shipments "
            "remain unscored. Review input compatibility."
        )

    st.divider()

    if kpi["total_shipments"] > 0:

        render_risk_distribution(kpi)

        st.divider()

        render_shipping_risk(shipping)

        st.divider()

        render_regional_risk(regions)

        st.divider()

        render_high_risk_shipments(high_risk)

        st.divider()

        render_shipment_register(shipments)

        st.divider()

    render_model_performance()

    st.caption(
        "Supply Chain Control Tower v2.0 | "
        "Developed by Kattubadi Mohammed Wayiz"
    )
