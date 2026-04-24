# Business Intelligence Dashboard

A production-style BI stack: star-schema synthetic sales data → SQLite warehouse
→ DAX-equivalent KPI measures in Pandas → multi-page interactive Streamlit
dashboard, plus a full Power BI rebuild spec (model + DAX).

## Problem
Executives need one dashboard to answer: *Are we growing? Where's the margin?
Which segments carry the quarter?* This project models real retail data with a
proper star schema and exposes KPIs (Revenue, Profit, Margin %, AOV, YoY Growth)
through drillable pages.

## Tech stack
**Power BI** (model + DAX spec) · **SQL / SQLite** (star schema) ·
**Python** · **Pandas** · **Power Query–equivalent transforms** · **Streamlit** · **Plotly**

## Data model
```
dim_date ─┐
dim_product ─┼─► fact_sales  (80k rows, 4 years)
dim_region ──┘
```

## Project structure
```
business-intelligence-dashboard/
├── data/generate_data.py     # star-schema synthetic generator
├── src/
│   ├── data_loader.py        # CSVs → SQLite
│   ├── transform.py          # joined fact view + measures
│   └── analysis.py           # DAX-equivalent KPI functions
├── sql/queries.sql           # 5 analytical queries (LAG, pivots, CTEs)
├── notebooks/eda.ipynb
├── app/streamlit_app.py      # 4-page dashboard (Overview/Products/Regions/Trends)
└── powerbi/                  # full model + DAX + page spec
```

## How to run
```bash
pip install -r requirements.txt
python data/generate_data.py
python -m src.data_loader
streamlit run app/streamlit_app.py
```

## Dashboard features
- Global filters: Year, Country, Product Segment
- 4 pages: **Overview**, **Products**, **Regions**, **Trends**
- KPI header: Revenue, Profit, Margin %, Orders, AOV
- Treemap coloured by margin, YoY bar, quarterly area chart

## Author
**Sahil Bhalerao** — [LinkedIn](https://www.linkedin.com/in/sahil-bhalerao-0052151b8/)

## License
MIT
