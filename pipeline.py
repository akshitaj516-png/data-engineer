"""
=============================================================
  RetailMart Pvt. Ltd. — Data Engineering Pipeline
  Author  : Junior Data Engineer
  Project : Sales Data Cleaning, Transformation & Reporting
=============================================================
"""

import pandas as pd
import numpy as np
import sqlite3
import os

# ─────────────────────────────────────────────
# CONFIGURATION
# ─────────────────────────────────────────────
DATA_DIR  = os.path.dirname(os.path.abspath(__file__))
DB_PATH   = os.path.join(DATA_DIR, "retailmart.db")
TABLE_NAME = "retail_sales"

SALES_FILE    = os.path.join(DATA_DIR, "sales_data.csv")
PRODUCTS_FILE = os.path.join(DATA_DIR, "products.csv")
STORES_FILE   = os.path.join(DATA_DIR, "stores.csv")


# ═══════════════════════════════════════════════════════════
#  TASK 1 — Data Ingestion
# ═══════════════════════════════════════════════════════════

def load_data():
    """
    Task 1.1 — Load all three CSV files into pandas DataFrames.
    Task 1.2 — Check and report missing values.
    """
    print("\n" + "═" * 60)
    print("  TASK 1 : DATA INGESTION")
    print("═" * 60)

    # --- Load ---
    sales_df    = pd.read_csv(SALES_FILE)
    products_df = pd.read_csv(PRODUCTS_FILE)
    stores_df   = pd.read_csv(STORES_FILE)

    # --- Shape & Preview ---
    for name, df in [("sales_data", sales_df),
                     ("products",   products_df),
                     ("stores",     stores_df)]:
        print(f"\n📄 {name}.csv  →  Shape: {df.shape}")
        print(df.head())

    # --- Missing Values Summary ---
    print("\n" + "─" * 60)
    print("  Missing Value Summary")
    print("─" * 60)
    for name, df in [("sales_data", sales_df),
                     ("products",   products_df),
                     ("stores",     stores_df)]:
        nulls = df.isnull().sum()
        nulls = nulls[nulls > 0]
        if nulls.empty:
            print(f"✅  {name}: No missing values")
        else:
            print(f"⚠️   {name}:\n{nulls}\n")

    return sales_df, products_df, stores_df


# ═══════════════════════════════════════════════════════════
#  TASK 2 — Data Cleaning
# ═══════════════════════════════════════════════════════════

def clean_data(sales_df):
    """
    Task 2.3 — Remove duplicate rows.
    Task 2.4 — Fill/drop missing quantity & amount.
    Task 2.5 — Fix data types (date, float).
    """
    print("\n" + "═" * 60)
    print("  TASK 2 : DATA CLEANING")
    print("═" * 60)

    # --- 2.3 Remove Duplicates ---
    before = len(sales_df)
    sales_df = sales_df.drop_duplicates()
    after   = len(sales_df)
    print(f"\n🗑️  Duplicates found and removed : {before - after}")
    print(f"   Rows before: {before}  →  Rows after: {after}")

    # --- 2.4 Handle Missing Values ---
    sales_df["quantity"] = sales_df["quantity"].fillna(0)
    rows_before_drop = len(sales_df)
    sales_df = sales_df.dropna(subset=["amount"])
    print(f"\n🔧  Rows dropped (amount was NULL) : {rows_before_drop - len(sales_df)}")
    print(f"   Cleaned DataFrame shape : {sales_df.shape}")

    # --- 2.5 Fix Data Types ---
    sales_df["sale_date"] = pd.to_datetime(sales_df["sale_date"])
    sales_df["amount"]    = sales_df["amount"].astype(float)
    sales_df["quantity"]  = sales_df["quantity"].astype(int)
    print("\n✅  Data types corrected:")
    print(sales_df.dtypes)

    return sales_df


# ═══════════════════════════════════════════════════════════
#  TASK 3 — Data Transformation
# ═══════════════════════════════════════════════════════════

def transform_data(sales_df, products_df, stores_df):
    """
    Task 3.6  — Merge all DataFrames.
    Task 3.7  — Add total_revenue column; NumPy stats.
    Task 3.8  — Revenue per city.
    """
    print("\n" + "═" * 60)
    print("  TASK 3 : DATA TRANSFORMATION")
    print("═" * 60)

    # --- 3.6 Merge ---
    merged = (sales_df
              .merge(products_df, on="product_id", how="left")
              .merge(stores_df,   on="store_id",   how="left"))

    print(f"\n🔗  Merged DataFrame shape : {merged.shape}")
    print(merged.to_string(index=False))

    # --- 3.7 total_revenue + NumPy stats ---
    merged["total_revenue"] = merged["quantity"] * merged["price"]

    rev = merged["total_revenue"].values          # NumPy array
    print(f"\n📊  total_revenue stats (via NumPy):")
    print(f"   Mean  : ₹ {np.mean(rev):,.2f}")
    print(f"   Max   : ₹ {np.max(rev):,.2f}")
    print(f"   Min   : ₹ {np.min(rev):,.2f}")

    # --- 3.8 Revenue per city ---
    city_revenue = (merged
                    .groupby("city")["total_revenue"]
                    .sum()
                    .reset_index()
                    .rename(columns={"total_revenue": "city_total_revenue"})
                    .sort_values("city_total_revenue", ascending=False))

    print("\n🏙️  Total Revenue per City (Descending):")
    print(city_revenue.to_string(index=False))

    return merged


# ═══════════════════════════════════════════════════════════
#  TASK 4 — Data Loading (SQLite)
# ═══════════════════════════════════════════════════════════

def load_to_db(df):
    """
    Task 4.9  — Write merged DataFrame to SQLite.
    Task 4.10 — Top-3 best-selling products by quantity.
    """
    print("\n" + "═" * 60)
    print("  TASK 4 : DATA LOADING → SQLite")
    print("═" * 60)

    # --- 4.9 Write to SQLite ---
    conn = sqlite3.connect(DB_PATH)
    df.to_sql(TABLE_NAME, conn, if_exists="replace", index=False)
    print(f"\n💾  Data loaded into SQLite table '{TABLE_NAME}'")
    print(f"   Database file : {DB_PATH}")
    print(f"   Rows inserted : {len(df)}")

    # --- 4.10 Top-3 Best-Selling Products ---
    query_top3 = f"""
        SELECT
            product_name,
            category,
            SUM(quantity) AS total_quantity_sold
        FROM {TABLE_NAME}
        GROUP BY product_name, category
        ORDER BY total_quantity_sold DESC
        LIMIT 3;
    """
    top3 = pd.read_sql_query(query_top3, conn)
    print("\n🏆  Top 3 Best-Selling Products (by Quantity):")
    print(top3.to_string(index=False))

    conn.close()
    return top3


# ═══════════════════════════════════════════════════════════
#  TASK 5 — Reporting & Insights
# ═══════════════════════════════════════════════════════════

def generate_reports():
    """
    Task 5.11 — Revenue per store per day.
    Task 5.12 — Summary report.
    """
    print("\n" + "═" * 60)
    print("  TASK 5 : REPORTING & INSIGHTS")
    print("═" * 60)

    conn = sqlite3.connect(DB_PATH)

    # --- 5.11 Revenue per store per day ---
    query_store_day = f"""
        SELECT
            store_name,
            city,
            DATE(sale_date) AS sale_day,
            SUM(total_revenue) AS daily_revenue
        FROM {TABLE_NAME}
        GROUP BY store_name, city, sale_day
        ORDER BY sale_day, daily_revenue DESC;
    """
    store_day = pd.read_sql_query(query_store_day, conn)
    print("\n📅  Total Revenue per Store per Day:")
    print(store_day.to_string(index=False))

    # --- 5.12 Summary Report ---
    summary_query = f"""
        SELECT
            COUNT(*)                       AS total_transactions,
            ROUND(SUM(total_revenue), 2)   AS total_revenue,
            (SELECT city
             FROM {TABLE_NAME}
             GROUP BY city
             ORDER BY SUM(total_revenue) DESC
             LIMIT 1)                      AS top_city,
            (SELECT product_name
             FROM {TABLE_NAME}
             GROUP BY product_name
             ORDER BY SUM(quantity) DESC
             LIMIT 1)                      AS top_product
        FROM {TABLE_NAME};
    """
    summary = pd.read_sql_query(summary_query, conn)

    print("\n" + "═" * 60)
    print("  📋  BUSINESS SUMMARY REPORT — RetailMart Pvt. Ltd.")
    print("═" * 60)
    print(f"  Total Transactions  :  {summary['total_transactions'][0]}")
    print(f"  Total Revenue       :  ₹ {summary['total_revenue'][0]:,.2f}")
    print(f"  Top Selling City    :  {summary['top_city'][0]}")
    print(f"  Top Selling Product :  {summary['top_product'][0]}")
    print("═" * 60)

    conn.close()


# ═══════════════════════════════════════════════════════════
#  TASK 6 — Full Pipeline with Error Handling
# ═══════════════════════════════════════════════════════════

def run_pipeline():
    """
    Task 6.13 — Single function that runs the full pipeline.
    Task 6.14 — try-except for missing files and runtime errors.
    """
    print("\n" + "╔" + "═" * 58 + "╗")
    print("║     RetailMart Pvt. Ltd. — Data Pipeline Starting...   ║")
    print("╚" + "═" * 58 + "╝")

    # ── Step 1 : Check all required files exist ──────────────
    required_files = {
        "sales_data.csv" : SALES_FILE,
        "products.csv"   : PRODUCTS_FILE,
        "stores.csv"     : STORES_FILE,
    }
    for fname, fpath in required_files.items():
        if not os.path.exists(fpath):
            print(f"\n❌  ERROR : Required file '{fname}' not found at:\n   {fpath}")
            print("   Please place all CSV files in the same folder as this script.")
            return

    # ── Step 2 : Run all pipeline stages ─────────────────────
    try:
        # TASK 1 — Ingest
        sales_df, products_df, stores_df = load_data()

        # TASK 2 — Clean
        sales_df = clean_data(sales_df)

        # TASK 3 — Transform
        merged_df = transform_data(sales_df, products_df, stores_df)

        # TASK 4 — Load to DB
        load_to_db(merged_df)

        # TASK 5 — Report
        generate_reports()

        print("\n✅  Pipeline completed successfully!\n")

    except pd.errors.ParserError as e:
        print(f"\n❌  CSV Parsing Error — The file may be corrupted:\n   {e}")

    except sqlite3.Error as e:
        print(f"\n❌  Database Error:\n   {e}")

    except Exception as e:
        print(f"\n❌  Unexpected Error:\n   {type(e).__name__}: {e}")


# ─────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────
if __name__ == "__main__":
    run_pipeline()
