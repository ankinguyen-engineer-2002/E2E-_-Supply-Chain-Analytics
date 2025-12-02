import nbformat as nbf

nb = nbf.v4.new_notebook()

# Title and Introduction
nb.cells.append(nbf.v4.new_markdown_cell("""
# End-to-End Supply Chain Analytics (Full Edition) 📊
**Project:** Supply Chain Intelligence Platform
**Database:** PostgreSQL (Gold Layer - Star Schema)
**Goal:** Perform Descriptive, Diagnostic, Predictive, Prescriptive, and **Advanced** Analytics.
"""))

# Setup and Connection
nb.cells.append(nbf.v4.new_code_cell("""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sqlalchemy import create_engine
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix
import warnings
warnings.filterwarnings('ignore')

# Connect to PostgreSQL
# Connection String: postgresql+psycopg2://user:password@host:port/dbname
db_connection_str = 'postgresql+psycopg2://airflow:airflow@localhost:5432/supply_chain'
db_connection = create_engine(db_connection_str)

print("✅ Libraries imported and Database connection established.")
"""))

# Load Data
nb.cells.append(nbf.v4.new_markdown_cell("""
## 1. Data Loading (Gold Layer)
We will load the **Fact Table** joined with **Dimension Tables** to create a master analytical dataset.
"""))

nb.cells.append(nbf.v4.new_code_cell("""
query = \"\"\"
SELECT 
    f.order_id,
    f.order_date,
    f.shipping_date,
    f.sales,
    f.profit,
    f.quantity,
    f.discount_amount,
    f.shipping_mode,
    f.delivery_status,
    f.late_delivery_risk,
    f.days_for_shipping_real,
    f.days_for_shipping_scheduled,
    f.customer_id,  -- Added for Cohort/Churn
    f.product_id,   -- Added for Product Analysis
    c.customer_segment,
    c.customer_city,
    c.customer_country,
    p.category_name,
    p.department_name,
    p.product_name,
    l.market,
    l.order_region,
    l.order_country,
    l.order_city
FROM public_marts.fact_sales f
JOIN public_marts.dim_customers c ON f.customer_id = c.customer_id
JOIN public_marts.dim_products p ON f.product_id = p.product_id
JOIN public_marts.dim_locations l ON f.location_key = l.location_key
\"\"\"

df = pd.read_sql(query, db_connection)
df['order_date'] = pd.to_datetime(df['order_date'])
print(f"✅ Data Loaded. Shape: {df.shape}")
df.head()
"""))

# Level 1: Descriptive
nb.cells.append(nbf.v4.new_markdown_cell("""
## 2. Level 1: Descriptive Analytics 📉
**Goal:** Overview of Sales, Profit, and Volume.
"""))

nb.cells.append(nbf.v4.new_code_cell("""
# 1. Sales & Profit by Market
market_perf = df.groupby('market')[['sales', 'profit']].sum().reset_index().sort_values('sales', ascending=False)

fig = px.bar(market_perf, x='market', y='sales', color='profit', 
             title='Total Sales & Profit by Market',
             text_auto='.2s',
             color_continuous_scale='RdBu')
fig.show()
"""))

nb.cells.append(nbf.v4.new_code_cell("""
# 2. Sales Trend over Time
monthly_sales = df.set_index('order_date').resample('M')['sales'].sum().reset_index()

fig = px.line(monthly_sales, x='order_date', y='sales', 
              title='Monthly Sales Trend', markers=True)
fig.show()
"""))

# Level 2: Diagnostic
nb.cells.append(nbf.v4.new_markdown_cell("""
## 3. Level 2: Diagnostic Analytics 🔍
**Goal:** Why are we losing money in some areas? (Root Cause Analysis)
"""))

nb.cells.append(nbf.v4.new_code_cell("""
# 1. Profitability by Region (Drill Down)
# Identify regions with negative profit
region_profit = df.groupby('order_region')['profit'].sum().reset_index().sort_values('profit')

fig = px.bar(region_profit, x='profit', y='order_region', orientation='h',
             title='Profitability by Region (Identify Loss Makers)',
             color='profit', color_continuous_scale='RdBu')
fig.show()
"""))

nb.cells.append(nbf.v4.new_code_cell("""
# 2. Shipping Mode Efficiency
# Compare Scheduled vs Real shipping days
shipping_analysis = df.groupby('shipping_mode')[['days_for_shipping_real', 'days_for_shipping_scheduled']].mean().reset_index()

fig = px.bar(shipping_analysis, x='shipping_mode', y=['days_for_shipping_real', 'days_for_shipping_scheduled'],
             barmode='group', title='Avg Shipping Days: Real vs Scheduled')
fig.show()
"""))

# Level 3: Predictive
nb.cells.append(nbf.v4.new_markdown_cell("""
## 4. Level 3: Predictive Analytics 🔮
**Goal:** Predict **Late Delivery Risk** using Machine Learning.
"""))

nb.cells.append(nbf.v4.new_code_cell("""
# Feature Engineering
model_df = df[['shipping_mode', 'order_region', 'days_for_shipping_scheduled', 'late_delivery_risk']].copy()

# Encode Categorical Variables
model_df = pd.get_dummies(model_df, columns=['shipping_mode', 'order_region'], drop_first=True)

# Split Data
X = model_df.drop('late_delivery_risk', axis=1)
y = model_df['late_delivery_risk']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train Random Forest
rf_model = RandomForestClassifier(n_estimators=100, random_state=42)
rf_model.fit(X_train, y_train)

# Evaluate
y_pred = rf_model.predict(X_test)
print("Classification Report:")
print(classification_report(y_test, y_pred))

# Feature Importance
importances = pd.DataFrame({'feature': X.columns, 'importance': rf_model.feature_importances_})
importances = importances.sort_values('importance', ascending=False).head(10)

fig = px.bar(importances, x='importance', y='feature', orientation='h', title='Top Factors Influencing Late Delivery')
fig.show()
"""))

# Level 4: Prescriptive
nb.cells.append(nbf.v4.new_markdown_cell("""
## 5. Level 4: Prescriptive Analytics 💡
**Goal:** Recommend Shipping Mode Optimization.
**Scenario:** Identify orders sent via 'First Class' that could have been sent 'Standard' without being late.
"""))

nb.cells.append(nbf.v4.new_code_cell("""
# Simple Rule-Based Prescription
# If Real Days < Scheduled Days for Standard Class, we could have saved money.

# Filter for First Class orders that arrived very early (e.g., 2+ days early)
potential_savings = df[
    (df['shipping_mode'] == 'First Class') & 
    (df['days_for_shipping_real'] <= df['days_for_shipping_scheduled'] - 2)
]

print(f"Potential Optimization Opportunities: {len(potential_savings)} orders")
print(f"Estimated Cost Savings (assuming $10 diff per order): ${len(potential_savings) * 10:,.2f}")

# Visualize by Region
savings_by_region = potential_savings['order_region'].value_counts().reset_index()
savings_by_region.columns = ['Region', 'Optimizable Orders']

fig = px.bar(savings_by_region.head(10), x='Region', y='Optimizable Orders', 
             title='Top Regions for Shipping Cost Optimization')
fig.show()
"""))

# --- ADVANCED ANALYTICS SECTION ---

nb.cells.append(nbf.v4.new_markdown_cell("""
# 🚀 Advanced Analytics Section (Power BI Style)
Including Pareto Analysis, Cohort Retention, and Churn Rate.
"""))

# 1. Advanced Pareto Analysis
nb.cells.append(nbf.v4.new_markdown_cell("""
## 6. Advanced Pareto Analysis (80/20 Rule) 📉
**Goal:** Identify the top products driving 80% of sales.
**Technique:** Calculate Cumulative Percentage of Sales.
"""))

nb.cells.append(nbf.v4.new_code_cell("""
# Group by Product
product_sales = df.groupby('product_name')['sales'].sum().reset_index()
product_sales = product_sales.sort_values('sales', ascending=False)

# Calculate Cumulative Sales & Percentage
product_sales['cumulative_sales'] = product_sales['sales'].cumsum()
product_sales['total_sales'] = product_sales['sales'].sum()
product_sales['cumulative_percent'] = product_sales['cumulative_sales'] / product_sales['total_sales']

# Classify A, B, C
def classify_pareto(row):
    if row['cumulative_percent'] <= 0.80:
        return 'A (Top 80%)'
    elif row['cumulative_percent'] <= 0.95:
        return 'B (Next 15%)'
    else:
        return 'C (Bottom 5%)'

product_sales['pareto_class'] = product_sales.apply(classify_pareto, axis=1)

# Visualization (Dual Axis)
fig = go.Figure()
fig.add_trace(go.Bar(x=product_sales.head(50)['product_name'], y=product_sales.head(50)['sales'], name='Sales'))
fig.add_trace(go.Scatter(x=product_sales.head(50)['product_name'], y=product_sales.head(50)['cumulative_percent'], name='Cumulative %', yaxis='y2'))

fig.update_layout(
    title='Pareto Chart: Top 50 Products',
    yaxis=dict(title='Sales'),
    yaxis2=dict(title='Cumulative %', overlaying='y', side='right', range=[0, 1]),
    showlegend=True
)
fig.show()

print(product_sales['pareto_class'].value_counts())
"""))

# 2. Cohort Analysis (Retention)
nb.cells.append(nbf.v4.new_markdown_cell("""
## 7. Cohort Analysis (Retention Rate) 📅
**Goal:** Track customer retention over time.
**Technique:** Group customers by their first purchase month (Cohort) and track their activity in subsequent months.
"""))

nb.cells.append(nbf.v4.new_code_cell("""
# 1. Define Cohort Month (First Purchase Month)
df['order_month'] = df['order_date'].dt.to_period('M')
df['cohort_month'] = df.groupby('customer_id')['order_date'].transform('min').dt.to_period('M')

# 2. Calculate Cohort Index (Months since first purchase)
def get_date_int(df, column):
    year = df[column].dt.year
    month = df[column].dt.month
    return year, month

order_year, order_month = get_date_int(df, 'order_month')
cohort_year, cohort_month = get_date_int(df, 'cohort_month')

years_diff = order_year - cohort_year
months_diff = order_month - cohort_month

df['cohort_index'] = years_diff * 12 + months_diff + 1

# 3. Pivot Table for Retention
cohort_data = df.groupby(['cohort_month', 'cohort_index'])['customer_id'].nunique().reset_index()
cohort_pivot = cohort_data.pivot(index='cohort_month', columns='cohort_index', values='customer_id')

# Calculate Retention Rate (%)
cohort_size = cohort_pivot.iloc[:,0]
retention = cohort_pivot.divide(cohort_size, axis=0)

# Visualize Heatmap
fig = px.imshow(retention, 
                labels=dict(x="Months Since First Purchase", y="Cohort Month", color="Retention Rate"),
                x=retention.columns,
                y=retention.index.astype(str),
                color_continuous_scale='Blues',
                title="Customer Retention Heatmap")
fig.show()
"""))

# 3. Churn Rate Analysis
nb.cells.append(nbf.v4.new_markdown_cell("""
## 8. Churn Rate Analysis 🚪
**Goal:** Identify customers who have stopped buying.
**Definition:** Churned = No purchase in the last 90 days (relative to max date).
"""))

nb.cells.append(nbf.v4.new_code_cell("""
# Reference Date (Max Date in Dataset)
max_date = df['order_date'].max()
print(f"Analysis Date: {max_date}")

# Calculate Recency for each customer
customer_recency = df.groupby('customer_id')['order_date'].max().reset_index()
customer_recency['days_since_last_order'] = (max_date - customer_recency['order_date']).dt.days

# Define Churn Threshold (e.g., 90 days)
churn_threshold = 90
customer_recency['status'] = customer_recency['days_since_last_order'].apply(lambda x: 'Churned' if x > churn_threshold else 'Active')

# Visualize Churn Rate
churn_counts = customer_recency['status'].value_counts().reset_index()
churn_counts.columns = ['Status', 'Count']

fig = px.pie(churn_counts, values='Count', names='Status', 
             title=f'Customer Churn Rate (Threshold: {churn_threshold} days)',
             color_discrete_map={'Active':'green', 'Churned':'red'})
fig.show()

print(f"Total Customers: {len(customer_recency)}")
print(f"Churned Customers: {len(customer_recency[customer_recency['status']=='Churned'])}")
"""))

# Save the notebook
with open('analysis_notebook.ipynb', 'w', encoding='utf-8') as f:
    nbf.write(nb, f)

print("✅ Notebook 'analysis_notebook.ipynb' created successfully!")
