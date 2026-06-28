# 🛒 RetailMart Pvt. Ltd. — Data Engineering Pipeline

A complete end-to-end data pipeline built for a retail chain operating across India.  
Covers **ingestion → cleaning → transformation → SQL loading → reporting** using Python.

---

## 📁 Project Structure

```
retailmart_pipeline/
│
├── pipeline.py          ← Main pipeline script (all 6 tasks)
├── sales_data.csv       ← Raw sales transactions (with intentional noise)
├── products.csv         ← Product catalogue
├── stores.csv           ← Store master data
├── retailmart.db        ← SQLite database (auto-generated on run)
└── README.md            ← This file
```

---

## ⚙️ Tech Stack

| Tool / Library | Purpose |
|---|---|
| `pandas` | Data loading, cleaning, merging, grouping |
| `numpy` | Statistical computations on revenue |
| `sqlite3` | Loading data into a local SQL database |
| `os` | File path handling and existence checks |
| Python `try-except` | Error handling & pipeline resilience |

---

## 🚀 How to Run

```bash
# 1. Install dependencies
pip install pandas numpy

# 2. Run the pipeline
python pipeline.py
```

> All CSV files must be in the **same folder** as `pipeline.py`.

---

## 📋 Task Breakdown

### Task 1 — Data Ingestion
- Loads all 3 CSV files into DataFrames
- Prints shape, first 5 rows, and a null-value summary for each

### Task 2 — Data Cleaning
- Detects and removes **3 duplicate rows** from `sales_data`
- Fills missing `quantity` with `0`; drops rows where `amount` is NULL
- Converts `sale_date` → `datetime`, `amount` → `float`

### Task 3 — Data Transformation
- Merges all 3 DataFrames via LEFT JOIN on `store_id` and `product_id`
- Adds `total_revenue = quantity × price`
- Uses NumPy to compute mean / max / min of `total_revenue`
- Groups by `city` and sorts revenue in descending order

### Task 4 — Data Loading (SQLite)
- Writes the final DataFrame into a SQLite table: `retail_sales`
- Runs a SQL query to find the **Top 3 best-selling products** by quantity

### Task 5 — Reporting & Insights
- SQL query: Total revenue per store per day
- Python summary report: transactions, total revenue, top city, top product

### Task 6 — Pipeline & Error Handling
- `run_pipeline()` executes all steps in a single call
- `try-except` blocks handle missing files and unexpected runtime errors

---

## 📊 Sample Output Highlights

```
🏙️  Total Revenue per City (Descending):
     city  city_total_revenue
    Delhi            11890.94
  Kolkata             9193.98
Bengaluru             6293.94
  Chennai             4193.96
   Mumbai             4098.93

🏆  Top 3 Best-Selling Products (by Quantity):
          product_name      category  total_quantity_sold
    Samsung Galaxy M34   Electronics                   13
  Prestige Induction...  Kitchen App                   11
      boAt Rockerz 450         Audio                   10

📋  BUSINESS SUMMARY REPORT
  Total Transactions  :  20
  Total Revenue       :  ₹ 35,671.75
  Top Selling City    :  Delhi
  Top Selling Product :  Samsung Galaxy M34
```

---

## 🧠 Key Concepts Demonstrated

- Real-world **messy data** handling (nulls, duplicates, wrong types)
- Multi-source **data merging** with pandas
- **SQL analytics** via sqlite3 in Python
- Modular, **production-style code** with error handling
- **NumPy** for vectorised statistical operations

---

*Built as part of the RetailMart Data Engineer Technical Assignment.*
