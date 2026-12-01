
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = ROOT / "data" / "processed" / "cleaned_retail_sales.csv"
OUTPUT_FILE = ROOT / "data" / "processed" / "transformed_retail_sales.csv"

df = pd.read_csv(INPUT_FILE)

print("Input shape:", df.shape)

# Convert date column
df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")

# Create date-based features
df["year"] = df["order_date"].dt.year
df["month"] = df["order_date"].dt.month
df["month_name"] = df["order_date"].dt.month_name()
df["quarter"] = df["order_date"].dt.quarter

# Create customer segment based on sales amount
df["sales_segment"] = pd.cut(
    df["sales_amount"],
    bins=[float("-inf"), 5000, 20000, float("inf")],
    labels=["Low", "Medium", "High"]
)

# Create profit status
df["profit_status"] = df["profit"].apply(
    lambda value: "Profit" if value > 0
    else ("Loss" if value < 0 else "Break-even")
)

# Create discount category
df["discount_category"] = pd.cut(
    df["discount_pct"],
    bins=[float("-inf"), 0, 10, 20, float("inf")],
    labels=["No Discount", "Low Discount", "Medium Discount", "High Discount"],
    include_lowest=True
)

# Save transformed data
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUTPUT_FILE, index=False)

print("\nTransformed shape:", df.shape)
print("\nNew columns:")
print(["year", "month", "month_name", "quarter",
       "sales_segment", "profit_status", "discount_category"])

print("\nProfit status counts:")
print(df["profit_status"].value_counts())

print("\nMissing dates:", df["order_date"].isna().sum())
print("\nSaved file:", OUTPUT_FILE)
print(df[['month_name', 'month']].head(15))