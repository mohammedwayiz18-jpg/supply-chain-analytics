# Supply Chain Control Tower

[![Launch Live Dashboard](https://img.shields.io/badge/Launch_Live_Dashboard-Streamlit_V2-006D77?style=for-the-badge&logo=streamlit&logoColor=white)](https://supply-chain-analytics-pwygavyaqsztkarmkn2ank.streamlit.app/)

**Which products need a purchase review today, and where could a forecast miss leave us short?**

This portfolio project combines a simulated order stream, PostgreSQL inventory alerts and a Streamlit dashboard. It also evaluates delivery risk on historical DataCo orders and tests replenishment policies with synthetic demand.

[Dashboard tour](#dashboard-tour) · [Architecture](docs/architecture/supply-chain-architecture.png) · [Run locally](#try-the-dashboard-locally) · [GitHub Actions](https://github.com/mohammedwayiz18-jpg/supply-chain-analytics/actions/workflows/supply_chain_pipeline.yml)

| Explore the project | Dashboard preview | Supporting analysis |
|---|---|---|
| Demand forecasting | [Forecast KPIs](docs/screenshots/demand.webp) | [Product-level forecast errors](reports/forecast_evaluation/product_performance.csv) |
| Inventory planning | [Inventory KPIs](docs/screenshots/inventory.webp) | [Stockout scenarios](reports/simulation_optimization/stockout_predictions.csv) |
| Procurement | [Purchase KPIs](docs/screenshots/procurement.webp) | [Proposed purchases](reports/procurement/proposed_purchase_orders.csv) |

[Delivery risk ROC curve](reports/ml/roc_curve.png) · [Eight-stage pipeline run](https://github.com/mohammedwayiz18-jpg/supply-chain-analytics/actions/runs/52985475299) · [Historical analytics project](https://github.com/mohammedwayiz18-jpg/supply-chain-analytics/tree/main)

## What the analysis found

The results below describe the [December 31, 2026 simulation snapshot](https://github.com/mohammedwayiz18-jpg/supply-chain-analytics/tree/85df75d271741fc247ed321500f1969e9cab44be/reports). Later runs can change the reports on this branch.

| Planning question | Evidence | Decision |
|---|---|---|
| Did product-level model selection help? | Mean absolute error fell from 5.1125 to 4.451 units per product-day, a **12.94% reduction** over the last-observation baseline. | Keep a baseline comparison for each product. Four improved, two tied and two performed worse. |
| Where did forecasts fall short? | Total test demand was 3,325 units against a forecast of 2,902.4. Running shoes accounted for 292 units of the 422.6-unit net shortfall. | Review the running-shoes forecast first. The selected baseline predicted 390 units against 682 observed. |
| What needs attention first? | Office chairs had zero units on hand. Study desks had three. Both had a ten-day supplier lead time. | Review urgent supply options for these two products before reviewing larger orders. |

### Replenishment scenario

The scenario uses a 95% target cycle service level, fixed lead times and a seven-day review period. The policy triggers a review when on-hand stock reaches or falls below the reorder point.

| Product | On hand | Proposed purchase | Priority |
|---|---:|---:|---|
| Office chair | 0 | 120 | Emergency |
| Study desk | 3 | 142 | Critical |
| Running shoes | 107 | 247 | Urgent |
| Bluetooth speaker | 68 | 227 | Urgent |
| Smart watch | 79 | 102 | Standard |

The five proposals total **838 units**. Adding these to the 662 units across all eight products gives 1,500 units before further consumption. The calculation assumes no outstanding orders or backorders. No purchases are submitted.

The [inventory policy comparison](reports/simulation_optimization/policy_comparison.csv) shows why the 376-unit shortfall differs from the purchase quantity. The shortfall measures the gap to each reorder point. Proposed purchases also cover the next review period.

## Dashboard tour

These three views follow the same eight products through a 90-day synthetic demand scenario. The forecast measures model performance. The purchase policy uses average simulated demand and supplier lead times.

### 1. How much demand should we plan for?

The [forecast](reports/forecast_evaluation/evaluation_summary.json) projects **2,948 units** over 30 days. The held-out test produced 32.13% weighted absolute percentage error, so planners should check product-level misses before committing inventory.

![Demand dashboard showing 9,738 historical units and forecasts for 7, 14 and 30 days](docs/screenshots/demand.webp)

### 2. Where could inventory run out?

The [inventory review](reports/simulation_optimization/stockout_predictions.csv) found one product already out of stock and another at critical stock. The remaining seven products with estimated coverage averaged **6.34 days** of supply.

![Inventory dashboard showing 662 units on hand, a 376-unit shortfall and 6.34 days of average coverage](docs/screenshots/inventory.webp)

### 3. Which purchases need review?

The [purchase proposals](reports/procurement/proposed_purchase_orders.csv) cover **838 units across five products**. The projected total of 1,500 assumes all proposed units arrive before further consumption. No orders were placed.

![Procurement dashboard showing five proposed purchases, including one emergency and one critical purchase](docs/screenshots/procurement.webp)

## How the system works

![Supply Chain System Architecture](docs/architecture/supply-chain-architecture.png)

**Operational monitoring.** The [event generator](realtime/stream_pipeline.py) sends synthetic orders to the API. [PostgreSQL triggers](sql/inventory_automation.sql) update stock and create alerts. The dashboard queries [operational views](sql/realtime_views.sql). Processing orders represent incoming demand. A stockout can suppress recorded orders, so zero orders alone cannot establish zero demand.

**Forecast evaluation.** The [simulator](forecasting/demand_simulator.py) generates 720 product-days for eight products with weekend effects, promotions, trend and random variation. The [evaluation script](forecasting/forecast_evaluation.py) compares naive, moving average, weighted moving average, exponential smoothing and weekly seasonal naive forecasts.

1. Fit on the first 30 days and select the lowest validation MAE per product on days 31–60.
2. Refit the selected models on 60 days and evaluate on the final 30 days, giving 240 held-out predictions.
3. Refit on all 90 days to generate the next 30-day scenario.

[Held-out results](reports/forecast_evaluation/evaluation_summary.json) show 32.13% weighted absolute percentage error and a mean signed error of −1.76 units per product-day. One synthetic test period gives limited evidence about future performance. The [purchase engine](forecasting/purchase_recommendations.py) uses simulated average daily demand for planning. The forecast comparison is a separate experiment.

**Delivery risk.** A [logistic regression model](models/model_metadata.json) estimates late-delivery risk per historical order item from shipping mode, category and quantity. A chronological split kept each order together. On 22,301 test items, ROC AUC was 0.741, precision was 86.77% and recall was 54.02%. The model missed almost half of late items, so the dashboard supports human review. Unsupported inputs remain unscored.

## Try the dashboard locally

### Quick demo with published reports

Use Python 3.12 and PowerShell. This page reads the committed evaluation CSVs and runs without a database connection.

```powershell
git clone --branch realtime-v2 https://github.com/mohammedwayiz18-jpg/supply-chain-analytics.git
Set-Location supply-chain-analytics
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r dashboard/requirements.txt
.\.venv\Scripts\python.exe -m streamlit run dashboard/forecast_performance.py --server.port 8506
```

Open [localhost:8506](http://localhost:8506). Select **Running Shoes** to inspect the largest forecast miss, then **Wireless Headphones** to compare an improved forecast.

### Full control tower

Install the API dependencies alongside the dashboard packages.

```powershell
.\.venv\Scripts\python.exe -m pip install -r data/simulated/requirements-realtime.txt
```

Use a dedicated PostgreSQL demo database. Run the following SQL files in order in the database SQL editor.

1. [Create the schema](sql/realtime_schema.sql)
2. [Seed the simulated inventory](sql/inventory_seed.sql)
3. [Install inventory triggers and alerts](sql/inventory_automation.sql)
4. [Create operational views](sql/realtime_views.sql)
5. [Create shipment views](sql/shipment_analytics.sql)

Set `REALTIME_DATABASE_URL` in a local, untracked `.env` file at the repository root. Use your provider’s connection details and the `postgresql+psycopg://` driver prefix. Keep credentials out of Git and screenshots.

```powershell
.\.venv\Scripts\python.exe -m streamlit run dashboard/realtime_dashboard.py --server.port 8502
```

Open [localhost:8502](http://localhost:8502). For the optional transaction demo, run each command in a separate terminal from the repository root. Start the API first. The simulator changes the demo inventory. Stop each service with Ctrl+C.

```powershell
.\.venv\Scripts\python.exe -m uvicorn api.main:app --host 127.0.0.1 --port 8000
.\.venv\Scripts\python.exe -m realtime.stream_pipeline
.\.venv\Scripts\python.exe -m realtime.shipment_processor
```

## Automation and reproducibility

After generating orders, refresh the eight analytics stages locally.

```powershell
.\.venv\Scripts\python.exe -m automation.run_pipeline
```

The [pipeline](automation/run_pipeline.py) records stage durations, checks report generation and stops on failure. The [GitHub Actions workflow](https://github.com/mohammedwayiz18-jpg/supply-chain-analytics/blob/main/.github/workflows/supply_chain_pipeline.yml) runs from `main`, checks out `realtime-v2` and schedules a daily refresh at 03:30 UTC (09:00 IST). It requires a repository secret named `REALTIME_DATABASE_URL` and permission to update the report branch.

The workflow refreshes tracked simulation, optimization, procurement and evaluation reports. It does not run the continuous order generator or shipment processor. Local monitoring reads execution files under `reports/pipeline/`. Cloud runs are visible in [GitHub Actions](https://github.com/mohammedwayiz18-jpg/supply-chain-analytics/actions/workflows/supply_chain_pipeline.yml).

## Next experiment

Run rolling 30-day tests across multiple simulation seeds. Compare per-product bias and stockout frequency under the existing policy and a forecast-driven alternative before drawing conclusions about cost savings.

---

Built by [Kattubadi Mohammed Wayiz](https://github.com/mohammedwayiz18-jpg).
