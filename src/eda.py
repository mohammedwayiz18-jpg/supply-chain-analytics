import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = ROOT / "data/processed/final_supply_chain.csv"

FIGURES = ROOT / "reports/figures"

FIGURES.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid")


def save_chart(filename):

    plt.tight_layout()
    plt.savefig(FIGURES / filename, dpi=300)
    plt.close()

    print(f"Chart saved: {filename}")


def run_eda():

    print("Starting exploratory data analysis...")

    df = pd.read_csv(DATA_PATH, low_memory=False)

    print("Dataset shape:", df.shape)

    # 1. Monthly revenue trend

    monthly = (
        df.groupby("year_month")["sales_per_customer"]
        .sum()
        .sort_index()
    )

    plt.figure(figsize=(14, 6))

    monthly.plot(
        marker="o",
        color="#2563eb"
    )

    plt.title("Monthly Revenue Trend")
    plt.xlabel("Month")
    plt.ylabel("Revenue")
    plt.xticks(rotation=45)

    save_chart("01_monthly_revenue.png")

    # 2. Monthly profit trend

    monthly_profit = (
        df.groupby("year_month")["benefit_per_order"]
        .sum()
        .sort_index()
    )

    plt.figure(figsize=(14, 6))

    monthly_profit.plot(
        marker="o",
        color="#059669"
    )

    plt.title("Monthly Profit Trend")
    plt.xlabel("Month")
    plt.ylabel("Profit")
    plt.xticks(rotation=45)

    save_chart("02_monthly_profit.png")

    # 3. Shipping mode performance

    shipping = (
        df.groupby("shipping_mode")["late_delivery_flag"]
        .mean()
        .mul(100)
        .sort_values(ascending=False)
    )

    plt.figure(figsize=(10, 6))

    shipping.plot(
        kind="bar",
        color="#dc2626"
    )

    plt.title("Late Order-Item Rate by Shipping Mode")
    plt.xlabel("Shipping Mode")
    plt.ylabel("Late Delivery Rate (%)")
    plt.xticks(rotation=15)

    save_chart("03_shipping_performance.png")

    # 4. Top 10 profitable categories

    categories = (
        df.groupby("category_name")["benefit_per_order"]
        .sum()
        .nlargest(10)
        .sort_values()
    )

    plt.figure(figsize=(12, 7))

    categories.plot(
        kind="barh",
        color="#0d9488"
    )

    plt.title("Top 10 Product Categories by Profit")
    plt.xlabel("Total Profit")
    plt.ylabel("Product Category")

    save_chart("04_category_profit.png")

    # 5. Delivery status distribution

    plt.figure(figsize=(10, 6))

    sns.countplot(
        data=df,
        y="delivery_status",
        order=df["delivery_status"].value_counts().index
    )

    plt.title("Delivery Status Distribution")
    plt.xlabel("Number of Order Items")
    plt.ylabel("Delivery Status")

    save_chart("05_delivery_status.png")

    # 6. Customer segment revenue

    segments = (
        df.groupby("customer_segment")["sales_per_customer"]
        .sum()
        .sort_values(ascending=False)
    )

    plt.figure(figsize=(10, 6))

    segments.plot(
        kind="bar",
        color="#7c3aed"
    )

    plt.title("Revenue by Customer Segment")
    plt.xlabel("Customer Segment")
    plt.ylabel("Revenue")
    plt.xticks(rotation=0)

    save_chart("06_customer_segment.png")

    # 7. Correlation analysis

    numerical_columns = [
        "sales_per_customer",
        "benefit_per_order",
        "product_price",
        "order_item_quantity",
        "days_for_shipping_real",
        "days_for_shipment_scheduled",
        "delivery_delay_days"
    ]

    correlation = df[numerical_columns].corr()

    plt.figure(figsize=(12, 8))

    sns.heatmap(
        correlation,
        annot=True,
        cmap="coolwarm",
        fmt=".2f",
        vmin=-1,
        vmax=1
    )

    plt.title("Supply Chain Correlation Analysis")

    save_chart("07_correlation_heatmap.png")

    print("\nEDA completed successfully!")
    print("All charts saved in:", FIGURES)


if __name__ == "__main__":
    run_eda()