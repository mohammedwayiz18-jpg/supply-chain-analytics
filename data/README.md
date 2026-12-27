
# Supply Chain Dataset Documentation

## Dataset Overview

This project uses the DataCo Smart Supply Chain
historical dataset to analyze business performance,
customer behavior, logistics efficiency, demand
patterns and inventory planning.

## Dataset Source

- Dataset: DataCo Smart Supply Chain
- Data Type: Historical transactional data
- Domain: Supply Chain and E-Commerce
- Source URL: Add the original dataset download URL

## Analytical Coverage

| Metric | Value |
|---|---:|
| Total Orders | 65,752 |
| Total Customers | 20,652 |
| Units Sold | 384,079 |
| Total Revenue | 33,054,402.38 |
| Total Profit | 3,966,902.97 |
| Profit Margin | 12.00% |
| Late Delivery Rate | 57.29% |

## Business Data Dictionary

| Field | Description |
|---|---|
| Order ID | Unique order identifier |
| Customer ID | Customer identifier |
| Product Name | Product information |
| Category Name | Product category |
| Sales | Sales transaction value |
| Order Item Quantity | Quantity purchased |
| Order Profit | Transaction profitability |
| Shipping Mode | Delivery method |
| Order Date | Order placement date |
| Shipping Date | Order shipment date |
| Late Delivery Risk | Late delivery indicator |

The table describes business concepts. Exact column
names may differ between raw and processed datasets.

## Data Processing

The dataset is processed using Python through:

- Data cleaning
- Missing value handling
- Data type conversion
- Duplicate validation
- Feature engineering
- Delivery performance calculations
- Business KPI aggregation

## Database Architecture

The PostgreSQL analytical database follows a star
schema architecture.

### Fact Table

- fact_orders

### Dimension Tables

- dim_customer
- dim_product
- dim_date
- dim_shipping

## Data Privacy

Raw and processed datasets should not be committed
to the public repository without reviewing their
redistribution permissions and personal information.

Database credentials are stored locally using
environment variables.

## Analytical Outputs

Aggregated analytical reports are available in
the reports directory for dashboard visualization.

## Limitations

- The dataset represents historical transactions.
- Forecasts do not represent real-time demand.
- Inventory levels are simulated.
- Inventory recommendations depend on assumptions.
- Actual business cost savings have not been measured.

## Reproducibility

1. Obtain the original dataset.
2. Place it in the data/raw directory.
3. Execute the data cleaning and feature engineering
   scripts in the appropriate order.
4. Configure the PostgreSQL database.
5. Generate analytical reports using main.py.
6. Launch the Streamlit dashboard.

## Attribution

Credit belongs to the original DataCo Smart Supply
Chain dataset creators. Review the original dataset
license and usage conditions before redistribution.
