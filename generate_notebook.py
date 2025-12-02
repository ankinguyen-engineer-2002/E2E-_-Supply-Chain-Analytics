import nbformat as nbf

nb = nbf.v4.new_notebook()

# Title and Introduction
nb.cells.append(nbf.v4.new_markdown_cell("""
# End-to-End Supply Chain Analytics 📊
**Project:** Supply Chain Intelligence Platform
**Database:** PostgreSQL (Gold Layer - Star Schema)
**Goal:** Perform Descriptive, Diagnostic, Predictive, and Prescriptive Analytics.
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

# Save the notebook
with open('analysis_notebook.ipynb', 'w', encoding='utf-8') as f:
    nbf.write(nb, f)

print("✅ Notebook 'analysis_notebook.ipynb' created successfully!")
