# BrightCart: Business Intelligence Dashboard (Tableau Public)

An interactive Tableau Public dashboard for **BrightCart**, a fictional Indian online store, covering sales, customers and regions for 2025.
It is the visual follow-up to the Week 3 SQL project and uses the same data.

> **Data is synthetic**: made-up customers, products and orders, so the insights describe this sample, not a real business.

**Live dashboard:** `<paste your Tableau Public link here>`

![Sales Overview](docs/screenshots/dashboard1.png) <!-- add after building -->
![Customers and Operations](docs/screenshots/dashboard2.png) <!-- add after building -->

## What the dashboard shows
**Dashboard 1: Sales Overview.** KPIs (revenue, profit, orders, average order value, margin, cancellation rate), monthly trend, revenue map by city, category performance, top N products, region split.
**Dashboard 2: Customers and Operations.** Customer segments (Gold, Silver, Bronze), lifetime value scatter, cancellation rate by payment method, weekday heat map, discount impact.
**Interactivity:** filters for month, category, region and payment method; click-to-filter actions between charts; a metric selector (Revenue, Profit, Orders); a Top N slider; helpful tooltips; buttons to switch dashboards.

## Key insights
- Revenue **₹17.85 lakh**, profit margin **35.2%**, average order value **₹3,906**.
- **South** India brings 67% of revenue; **Bengaluru** and **Chennai** are the top cities.
- **Electronics** has the most revenue (41%) but the lowest margin (27%); **Fashion** has the best margin (47.9%).
- **Oct to Nov** monthly revenue is about **61% higher** than the other months.
- **Cash on Delivery** orders are cancelled **12.8%** of the time against 3 to 5% for other payment methods.
- **14 Gold customers** (21% of buyers) generate **60.5%** of revenue.

## Repository structure
```
data/
  brightcart_sales.csv       order lines (837 rows)
  brightcart_orders.csv      orders (500 rows)
  brightcart_customers.csv   customers (80 rows)
  brightcart_dashboard_data.xlsx   the same three tables as one Excel file
  prepare_data.py            how the files were built from the SQL export
  source/                    raw export from the Week 3 MySQL database
docs/
  DASHBOARD_BUILD_GUIDE.md   step-by-step build instructions, calculated fields, actions
  data_dictionary.md
  dashboard_wireframe.png
  screenshots/               dashboard screenshots
workbook/
  BrightCart_Dashboard.twbx  Tableau workbook (add after building)
```

## How to open
1. Open the Tableau Public link above, or
2. Open `workbook/BrightCart_Dashboard.twbx` in the free **Tableau Public Desktop**.

## Tools
Tableau Public, Excel and CSV, Python (data preparation only), MySQL (source of the data).
