import nbformat as nbf

nb = nbf.v4.new_notebook()

# Title
nb.cells.append(nbf.v4.new_markdown_cell("""
# End-to-End Supply Chain Analytics (Advanced Edition) 🚀
**Focus:** Power BI-style Advanced Analytics (Pareto, Retention, Churn).
"""))

# Setup
nb.cells.append(nbf.v4.new_code_cell("""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sqlalchemy import create_engine
import warnings
warnings.filterwarnings('ignore')

# Connect to DB
db_connection_str = 'postgresql+psycopg2://airflow:airflow@localhost:5432/supply_chain'
db_connection = create_engine(db_connection_str)

# Load Data
query = \"\"\"
SELECT 
    f.order_id, f.order_date, f.customer_id, f.sales, f.profit, f.product_id,
    c.customer_city, c.customer_segment,
    p.product_name, p.category_name
FROM public_marts.fact_sales f
JOIN public_marts.dim_customers c ON f.customer_id = c.customer_id
JOIN public_marts.dim_products p ON f.product_id = p.product_id
\"\"\"
df = pd.read_sql(query, db_connection)
df['order_date'] = pd.to_datetime(df['order_date'])
print(f"✅ Data Loaded: {df.shape}")
"""))

# 1. Advanced Pareto Analysis
nb.cells.append(nbf.v4.new_markdown_cell("""
## 1. Advanced Pareto Analysis (80/20 Rule) 📉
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
## 2. Cohort Analysis (Retention Rate) 📅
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
## 3. Churn Rate Analysis 🚪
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

# Save
with open('advanced_analysis_notebook.ipynb', 'w', encoding='utf-8') as f:
    nbf.write(nb, f)

print("✅ Notebook 'advanced_analysis_notebook.ipynb' created successfully!")
