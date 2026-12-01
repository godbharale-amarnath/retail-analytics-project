
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_FILE = ROOT / "data" / "raw" / "retail_sales_dirty.csv"
OUTPUT_FILE = ROOT / "data" / "processed" / "cleaned_retail_sales.csv"

df = pd.read_csv(RAW_FILE)

print("Original shape:", df.shape)

# Remove duplicate rows
df = df.drop_duplicates().copy()

# Standardize column names
df.columns = (
    df.columns.str.strip()
    .str.lower()
    .str.replace(" ", "_", regex=False)
)

# Handle missing values
text_columns = df.select_dtypes(include=["object"]).columns
numeric_columns = df.select_dtypes(include="number").columns

for column in text_columns:
    df[column] = df[column].fillna("Unknown")

for column in numeric_columns:
    if df[column].isna().any():
        df[column] = df[column].fillna(df[column].median())

# Convert order_date to a consistent date format
if "order_date" in df.columns:
    df["order_date"] = pd.to_datetime(
        df["order_date"], errors="coerce"
    )

# Save cleaned data
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUTPUT_FILE, index=False, date_format="%Y-%m-%d")

print("\nCleaned shape:", df.shape)
print("\nMissing values after cleaning:")
print(df.isnull().sum())
print("\nDuplicate rows after cleaning:", df.duplicated().sum())
print("\nSaved file:", OUTPUT_FILE)
