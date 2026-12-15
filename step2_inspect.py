# src/step2_inspect.py
# Stage 1: inspect the raw Online Retail II file (both sheets).
import os
import pandas as pd

RAW_FILE = r"C:\Users\dell\Desktop\Dynamic_Pricing_Demand_Elasticity_Cost_to_Serve_Optimization\data\raw\online_retail_II.xlsx"

# --- 1. Excel-level inspection ---
xls = pd.ExcelFile(RAW_FILE)
print("Sheets:", xls.sheet_names)

# --- 2. Load both sheets ---
sheets = {}
for name in xls.sheet_names:
    df = pd.read_excel(xls, sheet_name=name)
    sheets[name] = df
    print("\n" + "=" * 70)
    print(f"SHEET: {name}")
    print("Shape:", df.shape)
    print("Columns:", list(df.columns))
    print("Dtypes:\n", df.dtypes)
    print("\nMissing values:\n", df.isna().sum())
    print("\nHead:\n", df.head(3))
    print("\nTail:\n", df.tail(3))

    # --- 3. Basic quality checks ---
    print("\n--- Quality checks ---")
    print("Duplicate rows:", df.duplicated().sum())
    print("Negative Quantity rows:", (df["Quantity"] < 0).sum())
    print("Zero Quantity rows:", (df["Quantity"] == 0).sum())
    print("Zero Price rows:", (df["Price"] == 0).sum())
    print("Negative Price rows:", (df["Price"] < 0).sum())
    print("Missing Description:", df["Description"].isna().sum())
    print("Missing Customer ID:", df["Customer ID"].isna().sum())
    print("Invoice starts with C (cancellations):",
          df["Invoice"].astype(str).str.startswith("C").sum())
    print("Date range:", df["InvoiceDate"].min(), "to", df["InvoiceDate"].max())
    print("Unique StockCodes:", df["StockCode"].nunique())
    print("Unique Customers:", df["Customer ID"].nunique())

# --- 4. Combined view ---
combined = pd.concat(sheets.values(), ignore_index=True)
print("\n" + "=" * 70)
print("COMBINED SHAPE:", combined.shape)
print("Combined date range:", combined["InvoiceDate"].min(), "to", combined["InvoiceDate"].max())
print("Combined unique StockCodes:", combined["StockCode"].nunique())