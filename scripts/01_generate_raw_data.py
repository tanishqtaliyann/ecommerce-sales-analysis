"""
01_generate_raw_data.py
Generates a synthetic, intentionally messy multi-category e-commerce
transactions dataset (~15,000 rows) that mimics real-world raw exports:
- Missing values in several columns
- Inconsistent date formats
- Inconsistent text casing / whitespace
- Duplicate rows
- Outlier / invalid values (negative quantities, absurd prices)
- Mixed currency-like price strings ("$19.99", "19.99", "19.99 ")
"""

import numpy as np
import pandas as pd
import random
from datetime import datetime, timedelta

rng = np.random.default_rng(42)
random.seed(42)

N = 15000

# ---------- Reference lookup data ----------
categories = {
    "Electronics": ["Wireless Earbuds", "Bluetooth Speaker", "Smartphone Case",
                     "USB-C Cable", "Power Bank", "Smartwatch", "Laptop Stand", "Webcam"],
    "Fashion": ["Men's T-Shirt", "Women's Dress", "Running Shoes", "Denim Jacket",
                "Leather Wallet", "Sunglasses", "Wool Scarf", "Sneakers"],
    "Home & Kitchen": ["Non-stick Pan", "Coffee Maker", "Vacuum Cleaner", "Bed Sheets Set",
                        "LED Desk Lamp", "Storage Boxes", "Cutlery Set", "Air Fryer"],
    "Beauty & Personal Care": ["Moisturizer", "Shampoo", "Perfume", "Electric Razor",
                                "Face Mask Set", "Hair Dryer", "Lipstick", "Sunscreen SPF50"],
    "Sports & Outdoors": ["Yoga Mat", "Dumbbell Set", "Camping Tent", "Water Bottle",
                           "Cycling Helmet", "Resistance Bands", "Hiking Backpack", "Football"],
    "Books & Stationery": ["Notebook Set", "Fiction Novel", "Desk Organizer", "Sketchbook",
                            "Fountain Pen", "Planner 2025", "Sticky Notes Pack", "Highlighter Set"],
}

base_prices = {
    "Wireless Earbuds": 29.99, "Bluetooth Speaker": 34.99, "Smartphone Case": 12.99,
    "USB-C Cable": 8.99, "Power Bank": 24.99, "Smartwatch": 89.99, "Laptop Stand": 22.99, "Webcam": 39.99,
    "Men's T-Shirt": 14.99, "Women's Dress": 39.99, "Running Shoes": 59.99, "Denim Jacket": 49.99,
    "Leather Wallet": 27.99, "Sunglasses": 19.99, "Wool Scarf": 17.99, "Sneakers": 64.99,
    "Non-stick Pan": 21.99, "Coffee Maker": 44.99, "Vacuum Cleaner": 119.99, "Bed Sheets Set": 32.99,
    "LED Desk Lamp": 18.99, "Storage Boxes": 15.99, "Cutlery Set": 26.99, "Air Fryer": 79.99,
    "Moisturizer": 13.99, "Shampoo": 9.99, "Perfume": 45.99, "Electric Razor": 34.99,
    "Face Mask Set": 11.99, "Hair Dryer": 29.99, "Lipstick": 12.99, "Sunscreen SPF50": 14.99,
    "Yoga Mat": 19.99, "Dumbbell Set": 54.99, "Camping Tent": 89.99, "Water Bottle": 9.99,
    "Cycling Helmet": 32.99, "Resistance Bands": 12.99, "Hiking Backpack": 49.99, "Football": 16.99,
    "Notebook Set": 7.99, "Fiction Novel": 11.99, "Desk Organizer": 16.99, "Sketchbook": 8.99,
    "Fountain Pen": 21.99, "Planner 2025": 13.99, "Sticky Notes Pack": 4.99, "Highlighter Set": 6.99,
}

cities = ["Mumbai", "Delhi", "Bengaluru", "Hyderabad", "Chennai", "Pune", "Kolkata",
          "Ahmedabad", "Jaipur", "Lucknow", "New York", "Los Angeles", "Chicago",
          "London", "Manchester", "Toronto", "Vancouver", "Sydney", "Melbourne"]

payment_methods = ["Credit Card", "Debit Card", "UPI", "Net Banking", "Cash on Delivery", "Wallet"]
segments = ["New", "Returning", "VIP"]

# messy variants for injecting inconsistency
def messy_case(s):
    choice = random.random()
    if choice < 0.25:
        return s.upper()
    elif choice < 0.45:
        return s.lower()
    elif choice < 0.55:
        return f"  {s}  "  # stray whitespace
    return s

date_start = datetime(2023, 1, 1)
date_end = datetime(2024, 12, 31)

def random_date():
    delta = date_end - date_start
    rand_days = random.randint(0, delta.days)
    return date_start + timedelta(days=rand_days)

def messy_date_format(dt):
    fmt_choice = random.random()
    if fmt_choice < 0.4:
        return dt.strftime("%Y-%m-%d")
    elif fmt_choice < 0.65:
        return dt.strftime("%d/%m/%Y")
    elif fmt_choice < 0.85:
        return dt.strftime("%m-%d-%Y")
    else:
        return dt.strftime("%d %b %Y")

def messy_price(p):
    choice = random.random()
    if choice < 0.3:
        return f"${p}"
    elif choice < 0.5:
        return f" {p} "
    elif choice < 0.6:
        return f"{p} USD" if random.random() < 0.5 else f"Rs.{p}"
    return str(p)

rows = []
for i in range(N):
    category = random.choice(list(categories.keys()))
    product = random.choice(categories[category])
    base_price = base_prices[product]

    # simulate small price variation (discounts/markups) per transaction
    price = round(base_price * rng.uniform(0.85, 1.15), 2)

    qty = rng.integers(1, 6)
    # inject a few invalid quantities
    if random.random() < 0.01:
        qty = -qty  # negative quantity error
    if random.random() < 0.005:
        qty = 0

    order_date = random_date()
    customer_id = f"CUST{rng.integers(1000, 5000)}"
    order_id = f"ORD{100000 + i}"

    city = random.choice(cities)
    payment = random.choice(payment_methods)
    segment = random.choice(segments)

    rating = rng.integers(1, 6) if random.random() > 0.15 else None  # 15% missing ratings

    row = {
        "Order ID": order_id,
        "Order Date": messy_date_format(order_date),
        "Customer ID": customer_id,
        "Category": messy_case(category) if random.random() < 0.3 else category,
        "Product Name": messy_case(product) if random.random() < 0.3 else product,
        "Unit Price": messy_price(price),
        "Quantity": qty,
        "City": messy_case(city) if random.random() < 0.2 else city,
        "Payment Method": payment if random.random() > 0.03 else None,  # missing payment
        "Customer Segment": segment,
        "Rating": rating,
    }
    rows.append(row)

df = pd.DataFrame(rows)

# Inject missing values in Category and City randomly
missing_idx_cat = df.sample(frac=0.02, random_state=1).index
df.loc[missing_idx_cat, "Category"] = None

missing_idx_city = df.sample(frac=0.015, random_state=2).index
df.loc[missing_idx_city, "City"] = None

# Inject some fully duplicate rows (~1%)
dup_rows = df.sample(frac=0.01, random_state=3)
df = pd.concat([df, dup_rows], ignore_index=True)

# Inject a few extreme outlier prices (data entry errors)
outlier_idx = df.sample(n=15, random_state=4).index
df.loc[outlier_idx, "Unit Price"] = df.loc[outlier_idx, "Unit Price"].apply(
    lambda x: str(float(str(x).replace("$", "").replace("USD", "").replace("Rs.", "").strip()) * 1000)
)

# Shuffle rows
df = df.sample(frac=1, random_state=5).reset_index(drop=True)

df.to_csv("/home/claude/ecommerce_project/data/raw_ecommerce_transactions.csv", index=False)
print("Raw messy dataset generated:", df.shape)
print(df.head(10))
