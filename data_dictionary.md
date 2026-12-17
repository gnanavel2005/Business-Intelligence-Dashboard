# Data dictionary

All data is **synthetic** (BrightCart, a fictional store, calendar year 2025). It is the same data as the Week 3 SQL project, exported from MySQL and prepared by `data/prepare_data.py`.

## brightcart_sales.csv: one row per order line (837 rows)
| Field | Meaning |
|---|---|
| order_item_id, order_id | line and order identifiers |
| order_date, month_start, month_name, month_num, year, weekday, day_type | date parts; `day_type` = Weekday or Weekend |
| festive_season | "Festive (Oct-Nov)" or "Regular" |
| status | Delivered, Cancelled or Returned |
| is_delivered | 1 if Delivered, otherwise 0 |
| payment_method | UPI, Credit Card, Debit Card, Cash on Delivery, Net Banking |
| customer_id, customer_name | customer |
| city, state, region, latitude, longitude | location; `region` = South, West, North or East |
| product_id, product_name, category | product |
| quantity, unit_price, discount_pct | units, price at sale (INR), discount % |
| discount_band | No discount, 5-10% off, 15-20% off |
| gross_sales | quantity x unit_price |
| revenue | quantity x unit_price x (1 - discount), all statuses |
| profit | revenue minus quantity x cost price, all statuses |
| delivered_revenue, delivered_profit | revenue and profit only for Delivered lines (0 otherwise); use these for KPIs |

## brightcart_orders.csv: one row per order (500 rows)
`order_id, order_date, status, payment_method, customer_id, city, region, order_lines, units, order_value, order_profit, is_delivered, is_cancelled, is_returned`

## brightcart_customers.csv: one row per customer (80 rows)
| Field | Meaning |
|---|---|
| customer_id, customer_name, city, state, region, signup_date, signup_year | profile |
| total_orders | all orders placed |
| delivered_orders, lifetime_value, lifetime_profit | Delivered orders only |
| first_order, last_order, days_since_last_order | blank for customers with no delivered order; days counted to 31 Dec 2025 |
| segment | Gold (lifetime value ≥ 40,000), Silver (≥ 12,000), Bronze, or Never bought |
| repeat_customer | Repeat (2+ delivered orders), One-time, Never bought |

Note: 13 customers are "Never bought": 12 never placed an order and 1 placed orders that were all cancelled or returned.

## Cleaning applied
- Dates parsed and split into parts; no missing values in the sales data.
- Cancelled and Returned orders are kept in the data (needed for cancellation analysis) but excluded from revenue and profit through `delivered_*` fields.
- Cities mapped to four regions and given latitude and longitude so the map works even if Tableau cannot geocode a city.
