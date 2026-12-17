# Build guide: BrightCart dashboard in Tableau Public

Follow these steps in **Tableau Public Desktop** (free). Wireframe: `docs/dashboard_wireframe.png`.
Colours used: purple `#7451c4`, orange `#ee8a3b`, lavender `#dccdf6`, pink `#f8cadb`, dark text `#2d2a32`.

> The formulas below use standard Tableau syntax, but they were written outside Tableau, so test each one as you go. If a field name differs on your screen (Tableau turns `delivered_revenue` into `Delivered Revenue`), use the name you see.

## 1. Connect the data
1. Download Tableau Public from public.tableau.com and sign in.
2. **Connect → Microsoft Excel** → open `data/brightcart_dashboard_data.xlsx`. (Or connect to the CSV files with **Text file**.)
3. Drag **Sales** onto the canvas. Drag **Customers** next to it; Tableau draws a relationship. Check it is `Customer Id = Customer Id`.
4. (Optional) drag **Orders** too, with `Order Id = Order Id`. The dashboard does not need it.

## 2. Clean and prepare the data (in the Data Source tab)
- **Data types:** `Order Date` and `Month Start` = Date; `Latitude` = Number (decimal), `Longitude` = Number (decimal).
- **Geographic roles:** right-click `State` → Geographic Role → State/Province; `City` → City. Set the country to India (Map → Edit Locations → Add country). Latitude/Longitude are already in the file if Tableau misses a city.
- **Rename** fields to friendly names (for example `Delivered Revenue` → `Revenue`). Hide `Order Item Id`, `Product Id`, `Month Num`, `Year`.
- **Hierarchies:** create `Region > State > City` and `Category > Product Name`.
- **Number formats:** set Revenue, Profit, Order value to Currency (custom) with ₹.
- **Check the data:** look for nulls in the Data Source tab (the Sales sheet has none). In Customers, `First Order`, `Last Order` and `Days Since Last Order` are blank for the 13 customers who never bought; this is expected.
- **Remember:** all revenue and profit KPIs use **Delivered** orders only (the columns `Delivered Revenue` and `Delivered Profit` already do this).

## 3. Calculated fields
Create these under **Analysis → Create Calculated Field**.

| Name | Formula |
|---|---|
| Orders (Delivered) | `COUNTD(IF [Status] = "Delivered" THEN [Order Id] END)` |
| Avg Order Value | `SUM([Delivered Revenue]) / [Orders (Delivered)]` |
| Profit Margin % | `SUM([Delivered Profit]) / SUM([Delivered Revenue])` |
| Cancel Rate | `COUNTD(IF [Status] = "Cancelled" THEN [Order Id] END) / COUNTD([Order Id])` |
| Repeat Rate | `COUNTD(IF [Repeat Customer] = "Repeat" THEN [Customer Id] END) / COUNTD(IF [Segment] <> "Never bought" THEN [Customer Id] END)` |
| MoM Growth % | `(SUM([Delivered Revenue]) - LOOKUP(SUM([Delivered Revenue]), -1)) / ABS(LOOKUP(SUM([Delivered Revenue]), -1))` |
| Selected Metric | `CASE [Metric] WHEN "Revenue" THEN SUM([Delivered Revenue]) WHEN "Profit" THEN SUM([Delivered Profit]) WHEN "Orders" THEN [Orders (Delivered)] END` |
| In Top N | `RANK(SUM([Delivered Revenue])) <= [Top N]` |
| Festive Flag | `IF [Month Num] = 10 OR [Month Num] = 11 THEN "Festive" ELSE "Regular" END` |

**Parameters** (right-click in the Data pane → Create Parameter):
- `Metric`: String, list = Revenue, Profit, Orders; default Revenue.
- `Top N`: Integer, range 3 to 10, step 1, default 5.
Right-click each parameter → **Show Parameter**.

## 4. Worksheets
Create one sheet per item. Name them exactly so the dashboard is easy to assemble.

**Dashboard 1: Sales Overview**
| Sheet | How to build it |
|---|---|
| KPI Revenue / Profit / Orders / AOV / Margin / Cancel | One sheet each: put the measure on **Text**, set the format, remove headers and gridlines. Revenue = `SUM(Delivered Revenue)` |
| Monthly Trend | `Month Start` (continuous, Month) on Columns; `Selected Metric` on Rows; line chart. Colour by `Festive Flag` (orange = Festive) or add a second axis. Add a **Trend line** |
| Revenue Map | Double-click `City` (map appears). `Delivered Revenue` on Size, `Profit Margin %` on Colour. Tooltip: city, revenue, orders |
| Category Performance | `Category` on Rows, `Delivered Revenue` on Columns (bars), `Profit Margin %` on Colour. Sort descending |
| Top Products | `Product Name` on Rows, `Delivered Revenue` on Columns. Put `In Top N` on Filters, set to True. Sort descending |
| Region Split | `Region` on Rows, `Delivered Revenue` on Columns, show **% of total** as a label (Quick table calculation) |

**Dashboard 2: Customers and Operations**
| Sheet | How to build it |
|---|---|
| Segments | `Segment` on Rows (leave out "Never bought" with a filter), `COUNTD(Customer Id)` and `SUM(Delivered Revenue)` side by side. Colour: Gold orange, Silver lavender, Bronze grey |
| LTV Scatter | Columns: `SUM(Delivered Orders)` by customer, Rows: `SUM(Lifetime Value)`. Put `Customer Name` on Detail, `Segment` on Colour (use the Customers table fields) |
| Cancel by Payment | `Payment Method` on Rows, `Cancel Rate` on Columns, sort descending. Highlight Cash on Delivery |
| Weekday Heatmap | `Month Name` on Columns, `Weekday` on Rows, `COUNTD(Order Id)` on Colour (square marks) |
| Discount Impact | `Discount Band` on Rows, `AVG(Quantity)` on Columns. Filter Status = Delivered |
| KPIs | Buying customers (`COUNTD` of customers with Segment ≠ Never bought), Repeat Rate, COD cancel rate |

## 5. Assemble the dashboards
1. **New Dashboard** → Size: **Fixed, 1200 x 800** (Tableau Public shows it well on desktop; also test the Phone layout in Device Preview).
2. Drag a **Horizontal** container to the top for the KPI sheets. Use **Floating** only for the title.
3. Place the sheets as in the wireframe. Use **Tiled** layout so nothing overlaps.
4. Add a title and a text box with a one-sentence takeaway above each chart (see "Insights to highlight" below).
5. Make Dashboard 2 the same way. Add a **Navigation** button on each dashboard to jump to the other.

## 6. Filters and interactivity
- **Filters:** on one sheet, right-click the filter → **Apply to Worksheets → All Using This Data Source** for `Month Start` (range), `Category`, `Region`, `Payment Method`. Show them as filter cards at the top.
- **Filter actions:** Dashboard → **Actions → Add Action → Filter**. Source: Category Performance, Revenue Map, Monthly Trend. Target: all other sheets. Run on **Select**.
- **Highlight action:** Segments → LTV Scatter, so clicking Gold highlights those customers.
- **Parameter controls:** show `Metric` and `Top N` on Dashboard 1.
- **Tooltips:** edit each tooltip so it reads like a sentence, for example "Electronics earned ₹7.3 L at a 27% margin".

## 7. Insights to highlight (as titles or annotations)
These numbers come from the data in this repo:
- Revenue **₹17.85 lakh**, profit margin **35.2%**, average order value **₹3,906**.
- **South** brings 67% of revenue (₹12.0 lakh); **Bengaluru** and **Chennai** lead.
- **Electronics** earns the most revenue (41%) but has the lowest margin (27%); **Fashion** has the best (47.9%).
- **Oct and Nov** average ₹2.17 lakh a month against ₹1.35 lakh for other months (+61%).
- **Cash on Delivery** orders are cancelled 12.8% of the time against 3 to 5% for other methods.
- **14 Gold customers** (21% of buyers) bring 60.5% of revenue; 82% of buyers order more than once.
- Deeper discounts (15 to 20%) go with more units per line (1.59 against 1.33).

## 8. Publish and save
1. **File → Save to Tableau Public As…**, sign in, give it a clear name ("BrightCart Sales and Customer Dashboard"). Your browser opens the published dashboard; **copy its link**.
2. Also save a copy of the workbook as a **.twbx** (File → Save As, or Download from the published page) into the `workbook/` folder of this repo.
3. Take screenshots of both dashboards (Dashboard → Export Image) and save them in `docs/screenshots/`.
4. Put the link and screenshots in `README.md` (placeholders are marked).

## 9. Check against the task
| Requirement | Where |
|---|---|
| Tableau Public dashboard from business datasets | Steps 1 to 5 |
| Connect and clean data | Steps 1 and 2 |
| Sales, customer and regional visualisations | Dashboard 1 (sales, region), Dashboard 2 (customers) |
| Filters and interactive elements | Step 6 |
| Highlight key insights | Step 7 |
| Workbook, datasets and documentation in GitHub | `workbook/`, `data/`, `docs/`, `README.md` |
