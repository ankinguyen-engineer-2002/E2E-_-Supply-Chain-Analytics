import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Set style
sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (10, 6)

# Load Data
try:
    df = pd.read_csv('DataCoSupplyChainDataset.csv', encoding='latin1')
    print("Data loaded successfully.")
except Exception as e:
    print(f"Error loading data: {e}")
    exit()

# Preprocessing (Mimic dbt transformations)
df.columns = [c.lower().replace(' ', '_').replace('(', '').replace(')', '').replace('-', '_') for c in df.columns]
# Rename specific columns to match notebook logic if needed, but snake_case should cover most.
# Key columns: sales, benefit_per_order (profit), market, order_region, shipping_mode, 
# days_for_shipping_real, days_for_shipping_scheduled, order_date

# Convert dates
df['order_date'] = pd.to_datetime(df['order_date_dateorders'])

# Create assets directory if not exists
if not os.path.exists('assets'):
    os.makedirs('assets')

# 1. Sales & Profit by Market
print("Generating Chart 1: Sales & Profit by Market...")
market_perf = df.groupby('market')[['sales', 'benefit_per_order']].sum().reset_index().sort_values('sales', ascending=False)

fig, ax1 = plt.subplots(figsize=(12, 6))
sns.barplot(data=market_perf, x='market', y='sales', color='skyblue', ax=ax1, label='Sales')
ax2 = ax1.twinx()
sns.lineplot(data=market_perf, x='market', y='benefit_per_order', color='red', marker='o', ax=ax2, label='Profit')

ax1.set_title('Total Sales & Profit by Market', fontsize=16)
ax1.set_ylabel('Sales ($)', color='skyblue')
ax2.set_ylabel('Profit ($)', color='red')
plt.savefig('assets/chart_1_market_sales_profit.png', bbox_inches='tight')
plt.close()

# 2. Profitability by Region (Horizontal Bar)
print("Generating Chart 2: Profitability by Region...")
region_profit = df.groupby('order_region')['benefit_per_order'].sum().reset_index().sort_values('benefit_per_order')

plt.figure(figsize=(10, 8))
colors = ['red' if x < 0 else 'green' for x in region_profit['benefit_per_order']]
sns.barplot(data=region_profit, y='order_region', x='benefit_per_order', palette=colors)
plt.title('Profitability by Region (Red = Loss)', fontsize=16)
plt.xlabel('Total Profit ($)')
plt.ylabel('Region')
plt.savefig('assets/chart_2_region_profitability.png', bbox_inches='tight')
plt.close()

# 3. Shipping Mode Efficiency
print("Generating Chart 3: Shipping Efficiency...")
shipping_analysis = df.groupby('shipping_mode')[['days_for_shipping_real', 'days_for_shipment_scheduled']].mean().reset_index()
shipping_melt = shipping_analysis.melt(id_vars='shipping_mode', var_name='Type', value_name='Days')

plt.figure(figsize=(10, 6))
sns.barplot(data=shipping_melt, x='shipping_mode', y='Days', hue='Type', palette='muted')
plt.title('Avg Shipping Days: Real vs Scheduled', fontsize=16)
plt.ylabel('Average Days')
plt.savefig('assets/chart_3_shipping_efficiency.png', bbox_inches='tight')
plt.close()

# 4. Pareto Chart (Top Products)
print("Generating Chart 4: Pareto Chart...")
product_sales = df.groupby('product_name')['sales'].sum().reset_index().sort_values('sales', ascending=False)
product_sales['cumulative_sales'] = product_sales['sales'].cumsum()
product_sales['total_sales'] = product_sales['sales'].sum()
product_sales['cumulative_percent'] = product_sales['cumulative_sales'] / product_sales['total_sales']

top_50 = product_sales.head(50)

fig, ax1 = plt.subplots(figsize=(14, 7))
sns.barplot(data=top_50, x='product_name', y='sales', color='steelblue', ax=ax1)
ax2 = ax1.twinx()
sns.lineplot(data=top_50, x='product_name', y='cumulative_percent', color='orange', marker='o', ax=ax2)
ax2.axhline(0.8, color='red', linestyle='--', label='80% Threshold')

ax1.set_xticklabels(ax1.get_xticklabels(), rotation=90, fontsize=8)
ax1.set_title('Pareto Chart: Top 50 Products', fontsize=16)
ax1.set_ylabel('Sales ($)')
ax2.set_ylabel('Cumulative %')
plt.tight_layout()
plt.savefig('assets/chart_4_pareto.png', bbox_inches='tight')
plt.close()

# 5. Cohort Analysis (Retention) - Simplified
print("Generating Chart 5: Cohort Retention...")
# Create cohort month
df['order_month'] = df['order_date'].dt.to_period('M')
df['cohort_month'] = df.groupby('customer_id')['order_date'].transform('min').dt.to_period('M')

# Filter for last 12 months to make it readable
latest_date = df['order_date'].max()
start_date = latest_date - pd.DateOffset(months=12)
df_cohort = df[df['order_date'] >= start_date].copy()

def get_date_int(df, column):
    year = df[column].dt.year
    month = df[column].dt.month
    return year, month

order_year, order_month = get_date_int(df_cohort, 'order_month')
cohort_year, cohort_month = get_date_int(df_cohort, 'cohort_month')
years_diff = order_year - cohort_year
months_diff = order_month - cohort_month
df_cohort['cohort_index'] = years_diff * 12 + months_diff + 1

cohort_data = df_cohort.groupby(['cohort_month', 'cohort_index'])['customer_id'].nunique().reset_index()
cohort_pivot = cohort_data.pivot(index='cohort_month', columns='cohort_index', values='customer_id')
cohort_size = cohort_pivot.iloc[:,0]
retention = cohort_pivot.divide(cohort_size, axis=0)

plt.figure(figsize=(12, 8))
sns.heatmap(retention, annot=True, fmt='.0%', cmap='Blues', vmin=0.0, vmax=0.5)
plt.title('Customer Retention Heatmap (Last 12 Months)', fontsize=16)
plt.savefig('assets/chart_5_cohort.png', bbox_inches='tight')
plt.close()

print("✅ All charts generated in 'assets/' folder.")
