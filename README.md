<<<<<<< HEAD
# E-Commerce Sales Analysis
**Python (Pandas, NumPy) · Matplotlib/Seaborn · Power BI**

End-to-end analysis of a 15,000-row, multi-category e-commerce transactions
dataset — from a messy raw export to a cleaned, analysis-ready dataset,
exploratory visualizations, and an interactive Power BI dashboard.

## Project structure
```
ecommerce_project/
├── data/
│   ├── raw_ecommerce_transactions.csv      # messy synthetic raw export (15,150 rows)
│   └── clean_ecommerce_transactions.csv    # cleaned, analysis-ready (15,000 rows)
├── scripts/
│   ├── 01_generate_raw_data.py             # builds the realistic messy dataset
│   ├── 02_clean_data.py                    # Pandas/NumPy cleaning pipeline
│   └── 03_visualize.py                     # Matplotlib/Seaborn EDA charts
├── notebooks/
│   └── ecommerce_sales_analysis.ipynb      # full workflow in one notebook
├── visuals/                                # 10 saved PNG charts
├── outputs/
│   ├── ecommerce_data_for_powerbi.csv      # import this into Power BI
│   ├── ecommerce_dashboard.html            # standalone interactive preview
│   ├── dashboard_data.json                 # KPIs/aggregates behind the HTML preview
│   └── summary_metrics.json                # headline numbers
└── README.md
```

## 1. Data cleaning (Pandas + NumPy)
The raw export deliberately contains the problems real e-commerce data pulls
have: mixed date formats (`2023-01-05`, `05/01/2023`, `01-05-2023`), currency
strings mixed with plain numbers (`"$29.99"`, `"29.99"`), inconsistent
casing/whitespace in categorical text, missing values across several columns,
duplicate rows, and invalid entries (negative quantities, $0 prices).

`scripts/02_clean_data.py` handles all of it:
- Parses every date format into one `datetime64` column, deriving `Order
  Year`, `Order Month`, and `Order Weekday`
- Strips a currency-format regex off price strings and casts to `float`
- Normalizes casing with a "smart title case" that preserves possessive
  apostrophes (`Women's Dress`) and known acronyms (`UPI`, `SPF50`)
- Fixes invalid quantities using NumPy's `np.where` (negative → absolute
  value; zero-price rows dropped as unrecoverable)
- Fills missing `Payment Method`/`City` as `"Unknown"` rather than guessing;
  imputes missing `Category` from the most common category for that product
- Drops exact duplicate rows
- Caps extreme outlier prices per category using the IQR method
- Adds an engineered `Revenue = Unit Price × Quantity` column

Result: raw `(15150, 11)` → clean `(15000, 16)`, zero unwanted nulls (rating
is allowed to stay missing — no rating submitted is real information, not a
data error).

## 2. Exploratory analysis (Matplotlib + Seaborn)
Ten charts in `visuals/`, covering:
1. Monthly revenue trend (2023–2024)
2. Revenue by category
3. Top 10 products by revenue
4. Customer segment share
5. Payment method popularity
6. Top 10 cities by revenue
7. Category × weekday order-volume heatmap
8. Rating distribution
9. Price distribution by category (boxplot)
10. Average order value by customer segment

### Headline findings
- **Total revenue:** ₹13,46,844 across 15,000 orders (avg order value ≈ ₹90)
- **Top category:** Fashion, followed closely by Home & Kitchen and Sports & Outdoors
- **Top single product by revenue:** Camping Tent
- **3,900 unique customers**, with "Returning" customers driving a
  disproportionate share of revenue versus "New"
- Order volume is fairly flat across weekdays with a slight weekend lift
- Only ~53% of orders carry a rating; of those, average rating sits at 2.99/5
  — worth flagging to merchandising as a satisfaction risk, not just a data
  gap

## 3. Power BI dashboard
I can't launch Power BI Desktop directly from here (it's a Windows app), so
I've prepared the exact import-ready file and a build guide instead of a
`.pbix` — this also means you can open it and make it genuinely yours for
your portfolio/interview walkthroughs.

**File to import:** `outputs/ecommerce_data_for_powerbi.csv`

### Steps
1. Open Power BI Desktop → **Get Data → Text/CSV** → select the file above.
2. In Power Query, confirm column types: `Order Date` = Date, `Unit Price` /
   `Revenue` = Decimal Number, `Quantity` = Whole Number, `Rating` = Decimal
   Number, everything else = Text. Click **Close & Apply**.
3. Create these DAX measures (Modeling → New Measure):
   ```
   Total Revenue     = SUM('ecommerce_data_for_powerbi'[Revenue])
   Total Orders      = COUNTROWS('ecommerce_data_for_powerbi')
   Avg Order Value   = DIVIDE([Total Revenue], [Total Orders])
   Unique Customers  = DISTINCTCOUNT('ecommerce_data_for_powerbi'[Customer ID])
   Avg Rating        = AVERAGE('ecommerce_data_for_powerbi'[Rating])
   ```
4. Build the report page:
   - **Card visuals** across the top: Total Revenue, Total Orders, Avg
     Order Value, Unique Customers, Avg Rating
   - **Line chart:** `Order Date` (by month) on X, `Total Revenue` on Y —
     the monthly trend
   - **Bar chart:** `Category` on Y, `Total Revenue` on X, sorted descending
   - **Bar chart:** Top 10 `Product Name` by `Total Revenue`
   - **Donut chart:** `Customer Segment` by `Total Orders`
   - **Map or bar chart:** `City` by `Total Revenue`
   - **Slicers:** `Order Date` (date range), `Category`, `Customer Segment`,
     `Payment Method` — so the whole page filters interactively
5. Apply a consistent theme (View → Themes) and title the page "E-Commerce
   Sales Overview."

### If you just need something to look at right now
`outputs/ecommerce_dashboard.html` is a standalone interactive preview
(built from the same aggregates as the Power BI file, in
`outputs/dashboard_data.json`) — open it directly in a browser. It mirrors
the KPI cards and charts you'd build in Power BI, so it's a good visual
reference while you build the real `.pbix`.

## How to reproduce
```bash
pip install pandas numpy matplotlib seaborn
python scripts/01_generate_raw_data.py   # builds the messy raw dataset
python scripts/02_clean_data.py          # cleans it, exports Power BI CSV
python scripts/03_visualize.py           # generates all 10 charts + metrics
```

## Notes on the dataset
This is a **synthetic** dataset generated to realistically mimic a
multi-category e-commerce export (so the project is self-contained and
reproducible). If you have a real dataset (e.g. Kaggle's "E-Commerce Data"
or your own company export), swap it in at `data/raw_ecommerce_transactions.csv`
with matching column names, or adjust `02_clean_data.py`'s column references
— the cleaning and analysis logic will work the same way.
=======
# ecommerce-sales-analysis
E-commerce sales analysis with Python, Pandas, Power BI
>>>>>>> 9302193012ee3d32584dc721e3336295f1960d02
