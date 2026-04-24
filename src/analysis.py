"""DAX-equivalent KPI measures, in pandas."""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass
class KPIs:
    revenue: float
    profit: float
    margin_pct: float
    orders: int
    aov: float
    units: int


def kpis(df: pd.DataFrame) -> KPIs:
    rev = float(df["net_revenue"].sum())
    prof = float(df["profit"].sum())
    orders = int(df["order_id"].nunique())
    return KPIs(
        revenue=rev,
        profit=prof,
        margin_pct=(prof / rev * 100) if rev else 0.0,
        orders=orders,
        aov=(rev / orders) if orders else 0.0,
        units=int(df["quantity"].sum()),
    )


def sales_by_period(df: pd.DataFrame, period: str = "month") -> pd.DataFrame:
    group_col = {"month": df["date"].dt.to_period("M").astype(str),
                 "quarter": df["quarter"],
                 "year": df["year"].astype(str)}[period]
    out = df.assign(_p=group_col).groupby("_p", as_index=False)["net_revenue"].sum()
    out.columns = [period, "revenue"]
    return out.sort_values(period)


def yoy_growth(df: pd.DataFrame) -> pd.DataFrame:
    y = df.groupby("year", as_index=False)["net_revenue"].sum().sort_values("year")
    y["yoy_pct"] = y["net_revenue"].pct_change() * 100
    return y


def by_dim(df: pd.DataFrame, col: str) -> pd.DataFrame:
    return (df.groupby(col, as_index=False)
              .agg(revenue=("net_revenue", "sum"),
                   profit=("profit", "sum"),
                   orders=("order_id", "nunique"))
              .assign(margin_pct=lambda d: d["profit"] / d["revenue"] * 100)
              .sort_values("revenue", ascending=False))
