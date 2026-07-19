"""
02_clean_data.py
Cleans the raw messy e-commerce transactions dataset:
- Parses inconsistent date formats -> single datetime dtype
- Strips/normalizes text casing (Category, Product Name, City)
- Parses messy price strings ($, USD, Rs., stray spaces) -> float
- Fixes invalid quantities (negative/zero) via NumPy conditional logic
- Handles missing values (Category, City, Payment Method, Rating)
- Removes duplicate rows
- Caps extreme outlier prices using IQR method
- Adds engineered columns: Revenue, Order Month, Order Year, Order Weekday
- Exports analysis-ready dataset for Python analysis AND Power BI
"""

import numpy as np
import pandas as pd

RAW_PATH = "/home/claude/ecommerce_project/data/raw_ecommerce_transactions.csv"
CLEAN_PATH = "/home/claude/ecommerce_project/data/clean_ecommerce_transactions.csv"
POWERBI_PATH = "/home/claude/ecommerce_project/outputs/ecommerce_data_for_powerbi.csv"

df = pd.read_csv(RAW_PATH)
print("Raw shape:", df.shape)
print("\nMissing values before cleaning:\n", df.isna().sum())

# ---------------------------------------------------------------
# 1. Remove exact duplicate rows
# ---------------------------------------------------------------
before = len(df)
df = df.drop_duplicates()
print(f"\nRemoved {before - len(df)} duplicate rows")

# ---------------------------------------------------------------
# 2. Standardize text columns: strip whitespace, title-case
#    (preserving possessive apostrophes and known acronyms like UPI/SPF)
# ---------------------------------------------------------------
import re

ACRONYMS = {"Upi": "UPI", "Spf50": "SPF50", "Led": "LED", "Usb-C": "USB-C", "Cod": "COD"}

def smart_title(text):
    if pd.isna(text):
        return text
    titled = str(text).strip().title()
    titled = re.sub(r"'S\b", "'s", titled)
    for wrong, right in ACRONYMS.items():
        titled = re.sub(rf"\b{wrong}\b", right, titled)
    return titled

text_cols = ["Category", "Product Name", "City", "Payment Method", "Customer Segment"]
for col in text_cols:
    df[col] = df[col].apply(smart_title)
    df[col] = df[col].replace({"None": np.nan, "Nan": np.nan})

# ---------------------------------------------------------------
# 3. Parse inconsistent date formats into a single datetime dtype
# ---------------------------------------------------------------
def parse_messy_date(val):
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m-%d-%Y", "%d %b %Y"):
        try:
            return pd.to_datetime(val, format=fmt)
        except (ValueError, TypeError):
            continue
    return pd.NaT

df["Order Date"] = df["Order Date"].apply(parse_messy_date)
print("\nUnparseable dates after standardization:", df["Order Date"].isna().sum())

# ---------------------------------------------------------------
# 4. Clean Unit Price: strip $, Rs., USD, whitespace -> float
# ---------------------------------------------------------------
def clean_price(val):
    if pd.isna(val):
        return np.nan
    s = str(val).replace("$", "").replace("USD", "").replace("Rs.", "").strip()
    try:
        return float(s)
    except ValueError:
        return np.nan

df["Unit Price"] = df["Unit Price"].apply(clean_price)

# ---------------------------------------------------------------
# 5. Fix invalid Quantity values using NumPy vectorized logic
#    - Negative quantities -> take absolute value (sign entry error)
#    - Zero quantities -> treat as missing, then impute with median
# ---------------------------------------------------------------
df["Quantity"] = np.where(df["Quantity"] < 0, np.abs(df["Quantity"]), df["Quantity"])
df["Quantity"] = df["Quantity"].replace(0, np.nan)
median_qty = int(df["Quantity"].median())
df["Quantity"] = df["Quantity"].fillna(median_qty).astype(int)

# ---------------------------------------------------------------
# 6. Handle missing Category / City FIRST (mode imputation) so the
#    per-category outlier capping below doesn't skip NaN rows
# ---------------------------------------------------------------
df["Category"] = df["Category"].fillna(df["Category"].mode()[0])
df["City"] = df["City"].fillna(df["City"].mode()[0])

# ---------------------------------------------------------------
# 6b. Cap extreme Unit Price outliers using a PER-CATEGORY IQR method
#     (global IQR would wrongly flag genuinely expensive categories,
#     e.g. Vacuum Cleaners, as outliers just because cheaper items
#     like Sticky Notes dominate the overall distribution)
# ---------------------------------------------------------------
def cap_outliers_by_group(group):
    Q1 = group.quantile(0.25)
    Q3 = group.quantile(0.75)
    IQR = Q3 - Q1
    upper = Q3 + 1.5 * IQR
    lower = max(0, Q1 - 1.5 * IQR)
    return group.clip(lower, upper)

before_prices = df["Unit Price"].copy()
df["Unit Price"] = df.groupby("Category")["Unit Price"].transform(cap_outliers_by_group)
outliers_capped = (before_prices != df["Unit Price"]).sum()
print(f"\nCapped {outliers_capped} outlier prices (per-category IQR method)")

# ---------------------------------------------------------------
# 7. Handle remaining missing values
# ---------------------------------------------------------------
# Payment Method: label explicitly as "Unknown" rather than guessing
df["Payment Method"] = df["Payment Method"].fillna("Unknown")

# Rating: leave as NaN (legitimate "no rating given"), but add a flag
df["Has Rating"] = df["Rating"].notna()

# Drop rows where Order Date failed to parse (can't be analyzed on a timeline)
before = len(df)
df = df.dropna(subset=["Order Date"])
print(f"Dropped {before - len(df)} rows with unparseable dates")

# ---------------------------------------------------------------
# 8. Feature engineering
# ---------------------------------------------------------------
df["Revenue"] = df["Unit Price"] * df["Quantity"]
df["Order Year"] = df["Order Date"].dt.year
df["Order Month"] = df["Order Date"].dt.to_period("M").astype(str)
df["Order Weekday"] = df["Order Date"].dt.day_name()

# ---------------------------------------------------------------
# 9. Final column order + type check
# ---------------------------------------------------------------
final_cols = [
    "Order ID", "Order Date", "Order Year", "Order Month", "Order Weekday",
    "Customer ID", "Customer Segment", "Category", "Product Name",
    "Unit Price", "Quantity", "Revenue", "City", "Payment Method",
    "Rating", "Has Rating"
]
df = df[final_cols].sort_values("Order Date").reset_index(drop=True)

print("\nFinal shape:", df.shape)
print("\nMissing values after cleaning:\n", df.isna().sum())
print("\nData types:\n", df.dtypes)

df.to_csv(CLEAN_PATH, index=False)
df.to_csv(POWERBI_PATH, index=False)
print(f"\nSaved cleaned dataset to:\n - {CLEAN_PATH}\n - {POWERBI_PATH}")
