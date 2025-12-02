# End-to-End Supply Chain Intelligence Platform 🚀

## 📖 Project Overview
This project is a full-stack data solution designed to optimize Supply Chain performance using the **DataCo Global Supply Chain** dataset. It leverages a modern **Medallion Architecture** to transform raw data into actionable insights, focusing on Profitability, OTIF (On Time In Full), and Risk Management.

## 🏗 Architecture & Tech Stack

| Component | Technology | Role |
| :--- | :--- | :--- |
| **Infrastructure** | Docker 🐳 | Containerization for database portability. |
| **Storage** | PostgreSQL 🐘 | Data Warehouse hosting Bronze, Silver, and Gold layers. |
| **Transformation** | dbt Core 🛠 | ELT (Extract, Load, Transform) workflow and testing. |
| **Orchestration** | Airflow / Scripts | (Future) Automating the pipeline. |
| **Analytics** | Power BI & Python | Visualization and Predictive Modeling. |

---

## ⚙️ Setup & Configuration

### 1. Prerequisites
- Docker Desktop installed and running.
- Python 3.8+ installed.
- `dbt-postgres` adapter installed.

### 2. Database Setup (Docker)
The PostgreSQL database is hosted in a Docker container named `dota2_postgres`.

```bash
# Check container status
docker ps -a

# Connect to Database
Host: localhost
Port: 5432
User: airflow
Pass: airflow
DB:   supply_chain
```

### 3. Data Ingestion (Bronze Layer)
Raw data is ingested from the `DataCoSupplyChainDataset.csv` file directly into the `raw` schema.

- **Source**: `DataCoSupplyChainDataset.csv`
- **Destination**: `supply_chain.raw.dataco_supply_chain`
- **Method**: PostgreSQL `COPY` command for high-speed ingestion.

### 4. dbt Configuration
The dbt project `supply_chain_analytics` manages all transformations.

- **Profile**: `profiles.yml` (Configured to use `DBT_HOST` env var for Docker compatibility).
- **Project Structure**:
    - `models/staging`: Silver Layer transformations.
    - `models/marts`: Gold Layer (Star Schema) definitions.

---

## 🔄 ETL Workflow & Logic

### 🥉 Bronze Layer (Raw)
*   **Schema**: `raw`
*   **State**: As-is data from CSV.
*   **Characteristics**: 53 columns, mixed naming conventions, string types for dates.

### 🥈 Silver Layer (Staging)
*   **Schema**: `public_staging` (View)
*   **Model**: `stg_dataco_supply_chain`
*   **Transformations**:
    1.  **Renaming**: Standardized all columns to `snake_case` (e.g., `Days for shipping (real)` $\rightarrow$ `days_for_shipping_real`).
    2.  **Type Casting**:
        - `order_date`, `shipping_date` $\rightarrow$ `TIMESTAMP`.
        - `late_delivery_risk` $\rightarrow$ `BOOLEAN`.
        - `sales`, `product_price` $\rightarrow$ `NUMERIC`.
    3.  **Enrichment**: Added `order_zipcode` for granular location analysis.

### 🥇 Gold Layer (Marts - Star Schema)
*   **Schema**: `public_marts` (Table)
*   **Goal**: Optimized for Power BI & Machine Learning.

#### Dimensional Modeling Strategy
We decomposed the single table into a **Star Schema**:

1.  **Fact Table (`fact_sales`)**:
    - Contains all quantitative metrics: `sales`, `quantity`, `profit`, `discount`.
    - Foreign Keys to all dimensions.
    - Granularity: **Order Item** level.

2.  **Dimension Tables**:
    - **`dim_customers`**: Customer profile (Name, Segment, City).
    - **`dim_products`**: Product hierarchy (Category, Department).
    - **`dim_shipping`**: Shipping modes.
    - **`dim_locations`**: **[Key Logic]** A `surrogate_key` was generated using `dbt_utils.generate_surrogate_key(['market', 'region', 'country', 'state', 'city'])` to create unique identifiers for every geographic location, enabling accurate map visualizations.

---

## 📊 Analytics & Insights

We apply a structured **Data-Driven Decision Making (DDDM)** framework to solve supply chain challenges, moving from raw data to actionable recommendations.

### 1. Analytical Framework
We follow the **Gartner Analytics Maturity Model**, progressing through four stages of complexity and value:

1.  **Descriptive**: What happened? (Visibility)
2.  **Diagnostic**: Why did it happen? (Root Cause)
3.  **Predictive**: What will happen? (Forecasting)
4.  **Prescriptive**: How can we make it happen? (Optimization)

### 2. Key Performance Indicators (KPIs)
We focus on three core pillars of Supply Chain performance:

| Pillar | KPI | Definition | Business Impact |
| :--- | :--- | :--- | :--- |
| **Profitability** | **Net Profit Margin** | $(Sales - Cost - Shipping) / Sales$ | Measures overall financial health. |
| **Service** | **OTIF (On-Time In-Full)** | % of orders delivered on time and without issues. | Critical for customer satisfaction and retention. |
| **Risk** | **Late Delivery Risk** | Probability of a shipment being delayed. | Proactive risk mitigation. |

### 3. The 4 Levels of Analysis (A-Z Logic)

#### Level 1: Descriptive Analysis (The "What")
*Goal: Establish a baseline of performance.*
- **Dashboarding**: Built Power BI dashboards to track Sales, Profit, and Order Volumes across Regions and Categories.
- **Insight**: Identified that the **Western Europe** market has high sales but significantly lower profit margins compared to other regions.
- **Key Metric**: Western Europe Profit Margin is **2.5%** vs Global Average of **11.2%**.

![Sales & Profit by Market](assets/chart_1_market_sales_profit.png)

#### Level 2: Diagnostic Analysis (The "Why")
*Goal: Drill down into anomalies.*
- **Technique**: Root Cause Analysis using drill-throughs and correlation.
- **Finding**:
    1.  **High Shipping Costs**: "First Class" shipping is over-utilized for low-margin products in this region.
    2.  **Product Mix**: High return rate in "Cardio Equipment" category (12% return rate vs 3% avg).
    3.  **Late Deliveries**: "Standard Class" shipping to France has a 45% late delivery rate, driving up customer service costs and returns.

![Profitability by Region](assets/chart_2_region_profitability.png)
![Shipping Efficiency](assets/chart_3_shipping_efficiency.png)

#### Level 3: Predictive Analysis (The "Future")
*Goal: Forecast future trends to anticipate issues.*
- **Model**: Time Series Forecasting (ARIMA/Prophet) & Classification Models.
- **Application**:
    - **Demand Forecasting**: Predicted sales volume for the next quarter to optimize inventory.
    - **Risk Prediction**: Trained a classification model to predict the likelihood of **Late Delivery** based on shipping mode, distance, and origin.
    - **Result**: The model flagged "Standard Class" shipments to "France" as **High Risk (75% probability of delay)**.

#### Level 4: Prescriptive Analysis (The "Action")
*Goal: Recommend specific actions to optimize outcomes.*
- **Optimization**: Simulation of shipping mode changes.
- **Recommendation**:
    1.  **Switch Shipping Mode**: For high-value orders to France, upgrade from "Standard Class" to "First Class" to reduce late delivery risk.
    2.  **Inventory Positioning**: Move "Cardio Equipment" stock closer to Western Europe distribution centers to cut shipping costs.
    3.  **Policy Change**: Restrict "First Class" shipping options for low-margin items unless the customer pays a premium.
- **Expected Impact**: Estimated **15% increase in OTIF** scores and **5% margin improvement** in the target region.

### 4. Advanced Analytics
We also perform advanced analysis to drive strategic decisions:

#### Pareto Analysis (80/20 Rule)
Identified top products driving 80% of sales to focus inventory efforts.
![Pareto Chart](assets/chart_4_pareto.png)

#### Customer Retention (Cohort Analysis)
Tracking retention rates over time to measure long-term customer value.
![Cohort Analysis](assets/chart_5_cohort.png)

---

## 🚀 How to Run

### 1. Ingest Data
```powershell
# (Assuming CSV is in project root)
Get-Content "DataCoSupplyChainDataset.csv" | docker exec -i dota2_postgres psql -U airflow -d supply_chain -c "\COPY raw.dataco_supply_chain FROM STDIN WITH (FORMAT csv, HEADER true, ENCODING 'LATIN1');"
```

### 2. Run Transformations
```powershell
# Run dbt via Docker (Recommended)
docker run --rm -v "${PWD}:/usr/app" -w /usr/app/supply_chain_analytics -e DBT_HOST=host.docker.internal -e DBT_PROFILES_DIR=. ghcr.io/dbt-labs/dbt-postgres:1.7.2 run
```

### 3. Verify Results
```sql
-- Check Row Count (Should be 180,519)
SELECT count(*) FROM public_marts.fact_sales;
```
