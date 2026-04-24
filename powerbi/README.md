# Power BI Dashboard — Business Intelligence

Star-schema model ready to drop into Power BI Desktop.

## Data source
Import the 4 CSVs from `../data/raw/`:
- `dim_date.csv`
- `dim_product.csv`
- `dim_region.csv`
- `fact_sales.csv`

Or connect directly to `../data/bi.db` via an ODBC/SQLite connector.

## Model (star schema)
```
dim_date  ──┐
dim_product ─┼──► fact_sales
dim_region ─┘
```
Relationships:
- `fact_sales[date_id]    → dim_date[date_id]`
- `fact_sales[product_id] → dim_product[product_id]`
- `fact_sales[region_id]  → dim_region[region_id]`

Mark `dim_date` as the date table (`date` column).

## DAX measures
```DAX
Gross Revenue   = SUMX(fact_sales, fact_sales[quantity] * RELATED(dim_product[list_price]))
Net Revenue     = SUMX(fact_sales, fact_sales[quantity] * RELATED(dim_product[list_price]) * (1 - fact_sales[discount_pct]/100))
COGS            = SUMX(fact_sales, fact_sales[quantity] * RELATED(dim_product[standard_cost]))
Profit          = [Net Revenue] - [COGS]
Gross Margin %  = DIVIDE([Profit], [Net Revenue])
Orders          = DISTINCTCOUNT(fact_sales[order_id])
Avg Order Value = DIVIDE([Net Revenue], [Orders])
Sales Growth %  = VAR prev = CALCULATE([Net Revenue], DATEADD(dim_date[date], -1, YEAR))
                  RETURN DIVIDE([Net Revenue]-prev, prev)
```

## Power Query suggestion
Use `dim_date` as-is (already has year/quarter/month/is_weekend cols) —
no additional transformation required.

## Suggested pages
1. **Overview** — KPI cards + monthly line chart + country bar
2. **Products** — segment donut, category treemap (coloured by margin %), top 15 SKUs
3. **Regions** — matrix of country × quarter revenue
4. **Trends** — YoY growth bar, quarterly area chart, weekend/weekday split
