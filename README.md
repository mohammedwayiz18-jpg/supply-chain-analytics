
# 📦 Supply Chain Analytics and Optimization

[![Launch Live Dashboard](https://img.shields.io/badge/Launch_Live_Dashboard-Streamlit_V2-006D77?style=for-the-badge&logo=streamlit&logoColor=white)](https://supply-chain-analytics-pwygavyaqsztkarmkn2ank.streamlit.app/)

[**Supply Chain Control Tower V2**](https://github.com/mohammedwayiz18-jpg/supply-chain-analytics/tree/realtime-v2) · [Dashboard screenshots](https://github.com/mohammedwayiz18-jpg/supply-chain-analytics/tree/realtime-v2#dashboard-tour) · [Architecture diagram](https://github.com/mohammedwayiz18-jpg/supply-chain-analytics/blob/realtime-v2/docs/architecture/supply-chain-architecture.png) · [Pipeline runs](https://github.com/mohammedwayiz18-jpg/supply-chain-analytics/actions/workflows/supply_chain_pipeline.yml)

An end-to-end data analytics project designed to analyze supply chain performance, identify logistics inefficiencies, forecast demand, and optimize inventory planning through data-driven decision-making.

## 🛠️ Technology Stack

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![Power BI](https://img.shields.io/badge/Power_BI-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![Git](https://img.shields.io/badge/Git-F05032?style=for-the-badge&logo=git&logoColor=white)

## 📌 Project Overview

This project transforms historical supply chain data into actionable business insights using Python, PostgreSQL, Power BI, and Streamlit.

The solution combines descriptive, diagnostic, predictive, and prescriptive analytics to support business decision-making.

## 🎯 Business Objectives

- Analyze revenue, profitability, and customer performance.
- Identify shipping inefficiencies and delivery risks.
- Evaluate product and category performance.
- Forecast future demand relative to historical data.
- Calculate safety stock and reorder points.
- Prioritize inventory using ABC classification.
- Automate analytical reporting and data quality checks.

## 🏗️ Project Architecture

```mermaid
flowchart TD
    A[DataCo Supply Chain Dataset] --> B[Data Cleaning]
    B --> C[Data Validation]
    C --> D[Feature Engineering]
    D --> E[PostgreSQL Database]
    E --> F[SQL Analytics]
    D --> G[Python Analytics]
    G --> H[Demand Forecasting]
    G --> I[Inventory Optimization]
    F --> J[Power BI Dashboard]
    G --> K[Analytical Reports]
    H --> K
    I --> K
    K --> L[Streamlit Application]
    K --> J
    K --> M[Automated Testing]
```

## 📊 Key Business Findings

Approximate results from the historical dataset:

| Business Metric | Result |
|---|---:|
| Total Revenue | 33.05 Million |
| Total Profit | 3.97 Million |
| Total Orders | 66,000 |
| Total Customers | 21,000 |
| Units Sold | 384,000 |
| Profit Margin | 12% |
| Late Delivery Rate | 57% |

The late delivery rate is measured at the eligible order-item level.

## 🔍 Analytical Modules

### 1. Data Cleaning and Feature Engineering

- Missing value handling
- Data type standardization
- Duplicate validation
- Date transformation
- Delivery delay calculations
- Business feature creation

### 2. PostgreSQL and SQL Analytics

- Fact and dimension tables
- Star schema data modeling
- SQL joins and aggregations
- Business KPI calculations
- Analytical SQL views

### 3. Exploratory Data Analysis

- Revenue and profitability trends
- Shipping performance analysis
- Product category analysis
- Customer performance analysis

### 4. Demand Forecasting

- Naive forecasting baseline
- Holt-Winters exponential smoothing
- Chronological train-test evaluation
- MAE and RMSE model comparison
- Six-month demand forecasting

### 5. Inventory Optimization

- ABC inventory classification
- Safety stock calculation
- Reorder point calculation
- Replenishment recommendations

Inventory recommendations are based on simulated
stock levels and the following assumptions:

- Target service level: 95%
- Lead time: 7 days
- Review period: 7 days

## 📈 Power BI Dashboards

The Power BI report contains:

1. Executive Overview
2. Logistics Performance
3. Product and Customer Analytics
4. Demand Forecasting and Inventory Optimization

## 🌐 Streamlit Application

The interactive application provides:

- Executive KPI cards
- Interactive Plotly visualizations
- Shipping mode filters
- Product category analysis
- Forecast model comparisons
- Inventory recommendations
- Downloadable CSV reports

## 📂 Project Structure

```text
supply-chain-analytics/
├── .streamlit/
├── dashboard/
│   └── app.py
├── data/
├── notebooks/
├── powerbi/
├── reports/
├── sql/
├── src/
│   ├── data_cleaning.py
│   ├── data_validation.py
│   ├── feature_engineering.py
│   ├── database.py
│   ├── eda.py
│   ├── kpi_analysis.py
│   ├── demand_forecasting.py
│   └── inventory_optimization.py
├── tests/
├── .env.example
├── .gitignore
├── main.py
├── requirements.txt
└── README.md
```

## 🚀 Installation and Setup

Clone the repository:

```bash
git clone https://github.com/mohammedwayiz18-jpg/supply-chain-analytics.git
cd supply-chain-analytics
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## ⚙️ Run Analytics Pipeline

Configure the dataset, cleaned data, PostgreSQL
database, and environment variables before running
the analytics pipeline.

```bash
python main.py
```

The pipeline executes:

- Exploratory data analysis
- KPI report generation
- Demand forecasting
- Inventory optimization
- Report validation
- Automated testing

## 🧪 Run Automated Tests

```bash
python -m pytest tests/ -v
```

## 💻 Launch Streamlit Dashboard

With the generated report CSV files available:

```bash
python -m streamlit run dashboard/app.py
```

Open:

http://localhost:8501

## 📚 Dataset

DataCo Smart Supply Chain historical dataset.

Raw and processed datasets are excluded from the
repository to protect customer information and
respect data redistribution requirements.

## ⚠️ Project Limitations

- Forecasts are based on historical demand.
- Inventory stock levels are simulated.
- Replenishment recommendations depend on
  assumed operational parameters.
- Actual cost savings have not been measured.
- The analytics pipeline requires prepared data
  and database configuration.

## 🔮 Future Enhancements

- Real-time supply chain monitoring
- Advanced demand forecasting models
- Supplier performance analytics
- Dynamic inventory optimization
- Cloud-based data pipelines
- Automated dashboard refresh

## 👨‍💻 Author

**Kattubadi Mohammed Wayiz**

Data Analyst | Python | SQL | Power BI |
Business Intelligence | Predictive Analytics

GitHub: https://github.com/mohammedwayiz18-jpg

---

⭐ If you find this project useful, consider
giving the repository a star.

[**View the V2 dashboard screenshots**](https://github.com/mohammedwayiz18-jpg/supply-chain-analytics/tree/realtime-v2#dashboard-tour)

[![GitHub Repository](https://img.shields.io/badge/GitHub-Source_Code-181717?style=for-the-badge&logo=github)](https://github.com/mohammedwayiz18-jpg/supply-chain-analytics)

## Supply Chain Control Tower V2

Explore [demand forecasting, inventory and procurement](https://github.com/mohammedwayiz18-jpg/supply-chain-analytics/tree/realtime-v2#dashboard-tour) or [run the full dashboard locally](https://github.com/mohammedwayiz18-jpg/supply-chain-analytics/tree/realtime-v2#try-the-dashboard-locally).
