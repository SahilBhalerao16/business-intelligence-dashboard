"""Join star schema into a denormalized fact frame + DAX-equivalent measures."""
from __future__ import annotations

import pandas as pd

from .data_loader import get_engine


def load_star() -> pd.DataFrame:
    engine = get_engine()
    fact = pd.read_sql("SELECT * FROM fact_sales", engine)
    d = pd.read_sql("SELECT * FROM dim_date", engine, parse_dates=["date"])
    p = pd.read_sql("SELECT * FROM dim_product", engine)
    r = pd.read_sql("SELECT * FROM dim_region", engine)
    df = fact.merge(d, on="date_id").merge(p, on="product_id").merge(r, on="region_id")
    df["gross_revenue"] = df["quantity"] * df["list_price"]
    df["net_revenue"]   = df["gross_revenue"] * (1 - df["discount_pct"] / 100)
    df["cogs"]          = df["quantity"] * df["standard_cost"]
    df["profit"]        = df["net_revenue"] - df["cogs"]
    return df
