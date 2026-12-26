import pandas as pd
import pytest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = BASE_DIR / "reports"

REPORT_FILES = [
    "executive_kpis.csv",
    "monthly_performance.csv",
    "shipping_performance.csv",
    "category_performance.csv",
    "demand_forecast.csv",
    "forecast_model_metrics.csv",
    "inventory_optimization.csv",
    "abc_analysis.csv"
]


# Test 1: Check whether report files exist
@pytest.mark.parametrize("filename", REPORT_FILES)
def test_report_exists(filename):
    assert (REPORTS_DIR / filename).is_file()


# Test 2: Check whether reports contain data
@pytest.mark.parametrize("filename", REPORT_FILES)
def test_report_not_empty(filename):
    df = pd.read_csv(REPORTS_DIR / filename)
    assert not df.empty


# Test 3: Validate executive revenue
def test_total_revenue():
    df = pd.read_csv(REPORTS_DIR / "executive_kpis.csv")
    assert df["total_revenue"].iloc[0] > 0


# Test 4: Validate total orders
def test_total_orders():
    df = pd.read_csv(REPORTS_DIR / "executive_kpis.csv")
    assert df["total_orders"].iloc[0] > 0


# Test 5: Validate delivery rate
def test_late_delivery_rate():
    df = pd.read_csv(REPORTS_DIR / "executive_kpis.csv")
    rate = df["late_delivery_rate_pct"].iloc[0]
    assert 0 <= rate <= 100


# Test 6: Validate profit margin calculation
def test_profit_margin():
    df = pd.read_csv(REPORTS_DIR / "executive_kpis.csv")
    row = df.iloc[0]

    expected = (
        row["total_profit"] / row["total_revenue"]
    ) * 100

    assert row["profit_margin_pct"] == pytest.approx(
        expected, abs=0.01
    )


# Test 7: Validate monthly revenue reconciliation
def test_monthly_revenue():
    monthly = pd.read_csv(
        REPORTS_DIR / "monthly_performance.csv"
    )

    executive = pd.read_csv(
        REPORTS_DIR / "executive_kpis.csv"
    )

    assert monthly["revenue"].sum() == pytest.approx(
        executive["total_revenue"].iloc[0],
        abs=1
    )


# Test 8: Validate shipping delivery rates
def test_shipping_delivery_rates():
    df = pd.read_csv(
        REPORTS_DIR / "shipping_performance.csv"
    )

    assert df["late_delivery_rate_pct"].between(
        0, 100
    ).all()


# Test 9: Validate shipping item counts
def test_shipping_item_counts():
    df = pd.read_csv(
        REPORTS_DIR / "shipping_performance.csv"
    )

    assert (df["late_items"] >= 0).all()

    assert (
        df["late_items"] <= df["eligible_items"]
    ).all()

    assert (
        df["eligible_items"] <= df["total_order_items"]
    ).all()


# Test 10: Validate inventory recommendations
def test_inventory_stock_levels():
    df = pd.read_csv(
        REPORTS_DIR / "inventory_optimization.csv"
    )

    assert (df["safety_stock"] >= 0).all()
    assert (df["reorder_point"] >= 0).all()