"""
03_visualize.py
Exploratory analysis + visualizations of the cleaned e-commerce dataset
using Matplotlib and Seaborn. Saves each chart as a PNG for the portfolio.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid", palette="viridis")
plt.rcParams["figure.dpi"] = 130
plt.rcParams["axes.titleweight"] = "bold"
plt.rcParams["axes.titlesize"] = 13

df = pd.read_csv("/home/claude/ecommerce_project/data/clean_ecommerce_transactions.csv",
                  parse_dates=["Order Date"])

OUT = "/home/claude/ecommerce_project/visuals"

# 1. Monthly revenue trend
monthly_rev = df.groupby("Order Month")["Revenue"].sum().reset_index()
plt.figure(figsize=(11, 5))
sns.lineplot(data=monthly_rev, x="Order Month", y="Revenue", marker="o", linewidth=2.2, color="#2E5EAA")
plt.xticks(rotation=45, ha="right")
plt.title("Monthly Revenue Trend (2023–2024)")
plt.xlabel("Month")
plt.ylabel("Revenue ($)")
plt.tight_layout()
plt.savefig(f"{OUT}/01_monthly_revenue_trend.png")
plt.close()

# 2. Revenue by category
cat_rev = df.groupby("Category")["Revenue"].sum().sort_values(ascending=False).reset_index()
plt.figure(figsize=(9, 5.5))
sns.barplot(data=cat_rev, y="Category", x="Revenue", palette="crest")
plt.title("Total Revenue by Category")
plt.xlabel("Revenue ($)")
plt.ylabel("")
plt.tight_layout()
plt.savefig(f"{OUT}/02_revenue_by_category.png")
plt.close()

# 3. Top 10 products by revenue
top_products = df.groupby("Product Name")["Revenue"].sum().sort_values(ascending=False).head(10).reset_index()
plt.figure(figsize=(9, 5.5))
sns.barplot(data=top_products, y="Product Name", x="Revenue", palette="mako")
plt.title("Top 10 Best-Selling Products by Revenue")
plt.xlabel("Revenue ($)")
plt.ylabel("")
plt.tight_layout()
plt.savefig(f"{OUT}/03_top10_products.png")
plt.close()

# 4. Customer segment distribution (share of revenue)
seg_rev = df.groupby("Customer Segment")["Revenue"].sum()
plt.figure(figsize=(6.5, 6.5))
colors = sns.color_palette("viridis", len(seg_rev))
plt.pie(seg_rev, labels=seg_rev.index, autopct="%1.1f%%", startangle=90,
        colors=colors, wedgeprops={"edgecolor": "white", "linewidth": 1.5})
plt.title("Revenue Share by Customer Segment")
plt.tight_layout()
plt.savefig(f"{OUT}/04_customer_segment_share.png")
plt.close()

# 5. Payment method popularity
plt.figure(figsize=(8, 5))
order = df["Payment Method"].value_counts().index
sns.countplot(data=df, y="Payment Method", order=order, palette="flare")
plt.title("Order Volume by Payment Method")
plt.xlabel("Number of Orders")
plt.ylabel("")
plt.tight_layout()
plt.savefig(f"{OUT}/05_payment_method_popularity.png")
plt.close()

# 6. Revenue by city (top 10)
city_rev = df.groupby("City")["Revenue"].sum().sort_values(ascending=False).head(10).reset_index()
plt.figure(figsize=(9, 5.5))
sns.barplot(data=city_rev, y="City", x="Revenue", palette="crest")
plt.title("Top 10 Cities by Revenue")
plt.xlabel("Revenue ($)")
plt.ylabel("")
plt.tight_layout()
plt.savefig(f"{OUT}/06_top10_cities.png")
plt.close()

# 7. Order weekday pattern (heatmap: weekday vs category order counts)
weekday_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
pivot = df.pivot_table(index="Category", columns="Order Weekday", values="Order ID", aggfunc="count")
pivot = pivot[weekday_order]
plt.figure(figsize=(10, 5.5))
sns.heatmap(pivot, cmap="YlGnBu", linewidths=0.5, annot=True, fmt="d", cbar_kws={"label": "Order Count"})
plt.title("Order Volume Heatmap: Category vs Weekday")
plt.xlabel("Weekday")
plt.ylabel("")
plt.tight_layout()
plt.savefig(f"{OUT}/07_category_weekday_heatmap.png")
plt.close()

# 8. Rating distribution
plt.figure(figsize=(8, 5))
sns.histplot(df.loc[df["Has Rating"], "Rating"], bins=5, discrete=True, color="#2E5EAA", edgecolor="white")
plt.title("Customer Rating Distribution")
plt.xlabel("Rating (1–5)")
plt.ylabel("Number of Orders")
plt.tight_layout()
plt.savefig(f"{OUT}/08_rating_distribution.png")
plt.close()

# 9. Price distribution by category (boxplot) - shows spread & outlier handling
plt.figure(figsize=(10, 6))
sns.boxplot(data=df, x="Unit Price", y="Category", palette="crest")
plt.title("Unit Price Distribution by Category (post-cleaning)")
plt.xlabel("Unit Price ($)")
plt.ylabel("")
plt.tight_layout()
plt.savefig(f"{OUT}/09_price_distribution_by_category.png")
plt.close()

# 10. Average order value by customer segment
aov = df.groupby("Customer Segment")["Revenue"].mean().sort_values(ascending=False).reset_index()
plt.figure(figsize=(7, 5))
sns.barplot(data=aov, x="Customer Segment", y="Revenue", palette="mako")
plt.title("Average Order Value by Customer Segment")
plt.xlabel("")
plt.ylabel("Average Revenue per Order ($)")
plt.tight_layout()
plt.savefig(f"{OUT}/10_avg_order_value_by_segment.png")
plt.close()

print("All 10 visualizations saved to:", OUT)

# ------------------- Summary stats for README / dashboard -------------------
summary = {
    "total_revenue": round(df["Revenue"].sum(), 2),
    "total_orders": df["Order ID"].nunique(),
    "unique_customers": df["Customer ID"].nunique(),
    "avg_order_value": round(df["Revenue"].mean(), 2),
    "top_category": cat_rev.iloc[0]["Category"],
    "top_product": top_products.iloc[0]["Product Name"],
    "avg_rating": round(df.loc[df["Has Rating"], "Rating"].mean(), 2),
    "date_range": f"{df['Order Date'].min().date()} to {df['Order Date'].max().date()}",
}
print("\nKey metrics summary:")
for k, v in summary.items():
    print(f"  {k}: {v}")

import json
with open("/home/claude/ecommerce_project/outputs/summary_metrics.json", "w") as f:
    json.dump(summary, f, indent=2)
