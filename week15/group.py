#1.The charts should be readable with clear titles, axis labels, and legends where appropriate.
#3. All of the code should be readable, though extra practise would not hurt.



import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

os.makedirs("charts", exist_ok=True)

df = pd.read_csv("data/clean_sales.csv", parse_dates=["order_date"])
print(df.head())


#--ex1--
#  Revenue by region


by_region = df.groupby("region")["revenue"].sum().reset_index()
by_region = by_region.sort_values(by="revenue", ascending=False)
print(by_region)

#plotting
plt.figure(figsize=(10, 5))
plt.bar(by_region['region'], by_region['revenue'], color=['#f59e0b', '#fbbf24', '#fcd34d', '#fde68a'])
plt.title('Total Revenue by Region')
plt.xlabel('Region')
plt.ylabel('Revenue ($)')
plt.tight_layout()
plt.savefig('charts/q1_revenue_by_region.png', dpi=300)
plt.show()

# The South is the top region with $605,455 in total revenue

#--ex2-- 
#Monthly revenue trend

df["month"] = df["order_date"].dt.month

monthly = df.groupby('month')['revenue'].sum().reset_index()
print(monthly)

avg_month = monthly['revenue'].mean()
peak = monthly.loc[monthly['revenue'].idxmax()]
pct_above = (peak['revenue'] / avg_month - 1) * 100
print(f"Peak month: {int(peak['month'])}, {pct_above:.1f}% above the monthly average")

#plotting
plt.figure(figsize=(10, 5))
plt.plot(monthly['month'], monthly['revenue'], marker='o', color='#60a5fa')
plt.title('Total Revenue by Month')
plt.xlabel('Month')
plt.ylabel('Revenue ($)')
plt.xticks(range(1, 13))  # show all 12 months on the x-axis
plt.tight_layout()
plt.savefig('charts/q2_monthly_trend.png', dpi=300)
plt.show()

# December is the peak month at about $199,684



#--ex3--
#Order size distribution

plt.figure(figsize=(10, 5))
plt.hist(df['revenue'], bins=20, color='#34d399', edgecolor='black')
plt.title('Distribution of Order Size')
plt.xlabel('Order Revenue ($)')
plt.ylabel('Number of Orders')
plt.tight_layout()
plt.savefig('charts/q3_order_distribution.png', dpi=300)
plt.show()

print("Median order size:", round(df['revenue'].median(), 2))
print("Mean order size:", round(df['revenue'].mean(), 2))

# The distribution is strongly shifted to the right (mean ~$409 vs median ~$145) because a few very large orders pull the mean up

#--ex4--
#Custom business question: most profitable month
#visualization type: bar chart 
by_month = df.groupby("month")["revenue"].sum().reset_index()
by_month = by_month.sort_values(by="month")
print(by_month)

best = by_month.loc[by_month["revenue"].idxmax()]
print(f"Most profitable month: {int(best['month'])} with ${best['revenue']:,.2f} in revenue")

month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
colors = ['#f87171' if m == best['month'] else '#a78bfa' for m in by_month['month']]

plt.figure(figsize=(10, 5))
plt.bar([month_names[int(m) - 1] for m in by_month['month']], by_month['revenue'], color=colors)
plt.title('Total Revenue by Month (Most Profitable Month Highlighted)')
plt.xlabel('Month')
plt.ylabel('Revenue ($)')
plt.tight_layout()
plt.savefig('charts/q4_custom.png', dpi=300)
plt.show()
#December is the most profitable month with $199,684 in revenue
#--ex5-- Seaborn version (of Q2 monthly trend)

plt.figure(figsize=(10, 5))
sns.lineplot(data=monthly, x='month', y='revenue', marker='o', color='#60a5fa')
plt.title('Total Revenue by Month (Seaborn)')
plt.xlabel('Month')
plt.ylabel('Revenue ($)')
plt.xticks(range(1, 13))
plt.tight_layout()
plt.savefig('charts/q5_seaborn_monthly_trend.png', dpi=300)
plt.show()

# Difference: the code is almost the same length, but seaborn takes the DataFrame and column
# names directly (data=, x=, y=) rather than taking columns separately. If you give it the raw
# df instead of the grouped one, it also automatically adds a shaded part band
# around the line, which matplotlib would not do on its own.


#--ex6-- Multiple aggregations
region_stats = df.groupby("region").agg({"revenue": "sum", "order_id": "count"}).reset_index()
region_stats["aov"] = region_stats["revenue"] / region_stats["order_id"]
print(region_stats.sort_values(by="aov", ascending=False))

# The South has the most orders (1,465).
# The North has the highest average order value (~$454 per order), even though it has fewer orders than the South.

