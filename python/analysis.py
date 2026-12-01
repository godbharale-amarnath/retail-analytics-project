
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
INPUT_FILE = ROOT / "data" / "processed" / "transformed_retail_sales.csv"
REPORT_DIR = ROOT / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT_FILE)

# Standardize text values
for column in df.select_dtypes(include=["object", "str"]).columns:
    df[column] = df[column].str.strip()

# Standardize category names
df["category"] = df["category"].str.title()

print("Standardized categories:")
print(sorted(df["category"].dropna().unique()))


print("=" * 45)
print("RETAIL ANALYTICS - BUSINESS ANALYSIS")
print("=" * 45)

# 1. Dataset overview
print("\n1. DATASET OVERVIEW")
print("Rows:", df.shape[0])
print("Columns:", df.shape[1])
print("Duplicate rows:", df.duplicated().sum())

# 2. Overall KPIs
print("\n2. KEY PERFORMANCE INDICATORS")
print("Total Revenue:", round(df["sales_amount"].sum(), 2))
print("Total Profit:", round(df["profit"].sum(), 2))
print("Total Orders:", df["order_id"].nunique())
print("Unique Customers:", df["customer_id"].nunique())
print("Average Order Value:", round(
    df.groupby("order_id")["sales_amount"].sum().mean(), 2
))

revenue = df["sales_amount"].sum()
profit = df["profit"].sum()
profit_margin = (profit / revenue * 100) if revenue else 0
print("Profit Margin (%):", round(profit_margin, 2))

# 3. Category performance
print("\n3. CATEGORY PERFORMANCE")
category_summary = (
    df.groupby("category", dropna=False)
    .agg(
        Revenue=("sales_amount", "sum"),
        Profit=("profit", "sum"),
        Orders=("order_id", "nunique")
    )
    .sort_values("Revenue", ascending=False)
)
category_summary["Profit_Margin_Percent"] = (
    category_summary["Profit"] / category_summary["Revenue"] * 100
).round(2)
print(category_summary)

# 4. Regional performance
print("\n4. REGION PERFORMANCE")
region_summary = (
    df.groupby("state", dropna=False)
    .agg(
        Revenue=("sales_amount", "sum"),
        Profit=("profit", "sum"),
        Orders=("order_id", "nunique")
    )
    .sort_values("Revenue", ascending=False)
)
print(region_summary)

# 5. Monthly revenue (only valid dates)
dated_df = df.dropna(subset=["order_date"]).copy()
dated_df["order_date"] = pd.to_datetime(
    dated_df["order_date"], errors="coerce"
)
dated_df = dated_df.dropna(subset=["order_date"])
dated_df["year_month"] = dated_df["order_date"].dt.to_period("M").astype(str)

monthly_summary = (
    dated_df.groupby("year_month")
    .agg(
        Revenue=("sales_amount", "sum"),
        Profit=("profit", "sum"),
        Orders=("order_id", "nunique")
    )
    .reset_index()
    .sort_values("year_month")
)

print("\n5. MONTHLY PERFORMANCE")
print(monthly_summary.to_string(index=False))
print("\nRows excluded from monthly analysis due to missing dates:", df["order_date"].isna().sum())

# Save summary CSV files
category_summary.to_csv(REPORT_DIR / "Category_Summary.csv")
region_summary.to_csv(REPORT_DIR / "Region_Summary.csv")
monthly_summary.to_csv(REPORT_DIR / "Monthly_Summary.csv", index=False)

# Save KPI summary
kpi_summary = pd.DataFrame({
    "KPI": [
        "Total Revenue", "Total Profit", "Total Orders",
        "Unique Customers", "Average Order Value",
        "Profit Margin (%)", "Rows in Dataset", "Missing Order Dates"
    ],
    "Value": [
        round(revenue, 2), round(profit, 2),
        df["order_id"].nunique(), df["customer_id"].nunique(),
        round(df.groupby("order_id")["sales_amount"].sum().mean(), 2),
        round(profit_margin, 2), len(df), df["order_date"].isna().sum()
    ]
})
kpi_summary.to_csv(REPORT_DIR / "KPI_Summary.csv", index=False)

print("\nAnalysis summary files saved in:", REPORT_DIR)

import matplotlib.pyplot as plt

# Create charts folder
CHART_DIR = ROOT / "reports" / "charts"
CHART_DIR.mkdir(parents=True, exist_ok=True)

# Chart 1: Revenue by category
category_chart = category_summary.sort_values("Revenue", ascending=False)

plt.figure(figsize=(10, 6))
category_chart["Revenue"].plot(kind="bar")
plt.title("Revenue by Product Category")
plt.xlabel("Category")
plt.ylabel("Revenue")
plt.xticks(rotation=35, ha="right")
plt.tight_layout()
plt.savefig(CHART_DIR / "revenue_by_category.png", dpi=150)
plt.close()

# Chart 2: Revenue by state
region_chart = region_summary.sort_values("Revenue", ascending=False)

plt.figure(figsize=(10, 6))
region_chart["Revenue"].plot(kind="bar")
plt.title("Revenue by State")
plt.xlabel("State")
plt.ylabel("Revenue")
plt.xticks(rotation=35, ha="right")
plt.tight_layout()
plt.savefig(CHART_DIR / "revenue_by_state.png", dpi=150)
plt.close()

# Chart 3: Monthly revenue trend
if not monthly_summary.empty:
    plt.figure(figsize=(12, 6))
    plt.plot(
        monthly_summary["year_month"],
        monthly_summary["Revenue"],
        marker="o"
    )
    plt.title("Monthly Revenue Trend")
    plt.xlabel("Month")
    plt.ylabel("Revenue")
    plt.xticks(rotation=60, ha="right")
    plt.tight_layout()
    plt.savefig(CHART_DIR / "monthly_revenue_trend.png", dpi=150)
    plt.close()

print("\nCharts saved in:", CHART_DIR)
print("Chart files:")
for chart_file in sorted(CHART_DIR.glob("*.png")):
    print(chart_file.name)
