import pandas as pd

from pathlib import Path
from database import get_engine

ROOT = Path(__file__).resolve().parents[1]

REPORTS = ROOT / "reports"

REPORTS.mkdir(parents=True, exist_ok=True)


def run_kpi_analysis():

    print("Starting business KPI analysis...")

    engine = get_engine()

    try:

        with engine.connect() as connection:

            # Executive KPIs

            kpis = pd.read_sql(
                "SELECT * FROM public.vw_executive_kpis",
                connection
            )

            # Monthly performance

            monthly = pd.read_sql(
                """
                SELECT *
                FROM public.vw_monthly_performance
                ORDER BY month
                """,
                connection
            )

            # Shipping performance

            shipping = pd.read_sql(
                """
                SELECT *
                FROM public.vw_shipping_performance
                ORDER BY late_delivery_rate_pct
                DESC NULLS LAST
                """,
                connection
            )

            # Category performance

            categories = pd.read_sql(
                """
                SELECT *
                FROM public.vw_category_performance
                ORDER BY profit DESC NULLS LAST
                """,
                connection
            )

    finally:

        engine.dispose()

    # Display executive KPIs

    print("\n--- EXECUTIVE KPIs ---\n")

    for column in kpis.columns:

        value = kpis.iloc[0][column]

        print(f"{column}: {value:,.2f}")

    # Export business reports

    kpis.to_csv(
        REPORTS / "executive_kpis.csv",
        index=False
    )

    monthly.to_csv(
        REPORTS / "monthly_performance.csv",
        index=False
    )

    shipping.to_csv(
        REPORTS / "shipping_performance.csv",
        index=False
    )

    categories.to_csv(
        REPORTS / "category_performance.csv",
        index=False
    )

    # Generate business insights

    insights = [
        "# Supply Chain Business Insights",
        "",
        "## Executive Performance",
        ""
    ]

    for column in kpis.columns:

        value = kpis.iloc[0][column]

        insights.append(
            f"- {column}: {value:,.2f}"
        )

    valid_shipping = shipping.dropna(
        subset=["late_delivery_rate_pct"]
    )

    if not valid_shipping.empty:

        worst_shipping = valid_shipping.iloc[0]

        insights.extend([
            "",
            "## Logistics Performance",
            "",
            f"- Highest late delivery rate: "
            f"{worst_shipping['shipping_mode']}",
            f"- Late delivery rate: "
            f"{worst_shipping['late_delivery_rate_pct']:.2f}%",
            "- Recommendation: Investigate shipment volumes, "
            "scheduled delivery targets and operational delays."
        ])

    valid_categories = categories.dropna(
        subset=["profit"]
    )

    if not valid_categories.empty:

        top_category = valid_categories.iloc[0]

        insights.extend([
            "",
            "## Product Profitability",
            "",
            f"- Highest-profit category: "
            f"{top_category['category_name']}",
            f"- Total profit: "
            f"{top_category['profit']:,.2f}",
            "- Recommendation: Review demand and inventory "
            "availability for this category."
        ])

    insights.extend([
        "",
        "## Metric Definitions",
        "",
        "- Late delivery rate is measured at order-item level.",
        "- Recommendations require further operational validation.",
        "- Observed relationships do not establish causation."
    ])

    report_path = REPORTS / "business_insights.md"

    report_path.write_text(
        "\n".join(insights),
        encoding="utf-8"
    )

    print("\nBusiness KPI analysis completed!")
    print("Reports saved in:", REPORTS)


if __name__ == "__main__":
    run_kpi_analysis()