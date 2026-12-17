"""Build the three dashboard datasets (CSV + one Excel workbook) from the BrightCart SQL export.
Input : sales_detail.tsv, customers.tsv  (exported from the Week 3 MySQL database)
Output: brightcart_sales.csv (one row per order line), brightcart_orders.csv (one row per order),
        brightcart_customers.csv (one row per customer), brightcart_dashboard_data.xlsx
Run from this folder:  python prepare_data.py source/sales_detail.tsv source/customers.tsv
"""
import sys

import numpy as np
import pandas as pd

GEO = {  # city: (region, latitude, longitude)
    "Chennai": ("South", 13.0827, 80.2707), "Coimbatore": ("South", 11.0168, 76.9558), "Madurai": ("South", 9.9252, 78.1198),
    "Bengaluru": ("South", 12.9716, 77.5946), "Hyderabad": ("South", 17.3850, 78.4867), "Kochi": ("South", 9.9312, 76.2673),
    "Mumbai": ("West", 19.0760, 72.8777), "Pune": ("West", 18.5204, 73.8567),
    "Delhi": ("North", 28.6139, 77.2090), "Kolkata": ("East", 22.5726, 88.3639),
}
sales = pd.read_csv(sys.argv[1], sep="\t", parse_dates=["order_date"])
cust = pd.read_csv(sys.argv[2], sep="\t", parse_dates=["signup_date"])

# ---------- sales (order line level) ----------
s = sales.copy()
s["year"] = s["order_date"].dt.year
s["month_num"] = s["order_date"].dt.month
s["month_name"] = s["order_date"].dt.strftime("%b")
s["month_start"] = s["order_date"].dt.to_period("M").dt.to_timestamp()
s["weekday"] = s["order_date"].dt.day_name()
s["day_type"] = np.where(s["order_date"].dt.dayofweek >= 5, "Weekend", "Weekday")
s["festive_season"] = np.where(s["month_num"].isin([10, 11]), "Festive (Oct-Nov)", "Regular")
s["is_delivered"] = (s["status"] == "Delivered").astype(int)
s["region"] = s["city"].map(lambda c: GEO[c][0])
s["latitude"] = s["city"].map(lambda c: GEO[c][1])
s["longitude"] = s["city"].map(lambda c: GEO[c][2])
s["gross_sales"] = (s["quantity"] * s["unit_price"]).round(2)
s["discount_band"] = np.select([s["discount_pct"] == 0, s["discount_pct"] <= 10], ["No discount", "5-10% off"], default="15-20% off")
s["delivered_revenue"] = s["revenue"] * s["is_delivered"]
s["delivered_profit"] = s["profit"] * s["is_delivered"]
s = s.rename(columns={"category_name": "category"})
cols = ["order_item_id", "order_id", "order_date", "year", "month_num", "month_name", "month_start", "weekday", "day_type", "festive_season",
        "status", "is_delivered", "payment_method", "customer_id", "customer_name", "city", "state", "region", "latitude", "longitude",
        "product_id", "product_name", "category", "quantity", "unit_price", "discount_pct", "discount_band", "gross_sales",
        "revenue", "profit", "delivered_revenue", "delivered_profit"]
s = s[cols]

# ---------- orders (order level) ----------
o = (s.groupby(["order_id", "order_date", "status", "payment_method", "customer_id", "city", "region"], as_index=False)
       .agg(order_lines=("order_item_id", "size"), units=("quantity", "sum"), order_value=("revenue", "sum"), order_profit=("profit", "sum")))
o["is_delivered"] = (o["status"] == "Delivered").astype(int)
o["is_cancelled"] = (o["status"] == "Cancelled").astype(int)
o["is_returned"] = (o["status"] == "Returned").astype(int)
o[["order_value", "order_profit"]] = o[["order_value", "order_profit"]].round(2)

# ---------- customers ----------
d = o[o["is_delivered"] == 1].groupby("customer_id").agg(delivered_orders=("order_id", "size"), lifetime_value=("order_value", "sum"),
        lifetime_profit=("order_profit", "sum"), first_order=("order_date", "min"), last_order=("order_date", "max"))
c = cust.merge(d, on="customer_id", how="left")
c["total_orders"] = c["customer_id"].map(o.groupby("customer_id").size()).fillna(0).astype(int)
c["delivered_orders"] = c["delivered_orders"].fillna(0).astype(int)
c[["lifetime_value", "lifetime_profit"]] = c[["lifetime_value", "lifetime_profit"]].fillna(0).round(2)
c["segment"] = np.select([c["delivered_orders"] == 0, c["lifetime_value"] >= 40000, c["lifetime_value"] >= 12000], ["Never bought", "Gold", "Silver"], default="Bronze")
c["region"] = c["city"].map(lambda x: GEO[x][0])
c["signup_year"] = c["signup_date"].dt.year
c["days_since_last_order"] = (pd.Timestamp("2025-12-31") - c["last_order"]).dt.days
c["repeat_customer"] = np.where(c["delivered_orders"] > 1, "Repeat", np.where(c["delivered_orders"] == 1, "One-time", "Never bought"))

for name, df in [("sales", s), ("orders", o), ("customers", c)]:
    df.to_csv(f"brightcart_{name}.csv", index=False, date_format="%Y-%m-%d")
with pd.ExcelWriter("brightcart_dashboard_data.xlsx", engine="openpyxl", date_format="YYYY-MM-DD", datetime_format="YYYY-MM-DD") as xw:
    s.to_excel(xw, sheet_name="Sales", index=False)
    o.to_excel(xw, sheet_name="Orders", index=False)
    c.to_excel(xw, sheet_name="Customers", index=False)
print(len(s), "order lines |", len(o), "orders |", len(c), "customers")
