"""Generate a star-schema synthetic BI dataset (fact_sales + dim tables)."""
from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from faker import Faker

SEED = 42
N_ORDERS = 80_000
N_PRODUCTS = 150
N_REGIONS = 12
START = datetime(2022, 1, 1)
END = datetime(2025, 12, 31)

OUT = Path(__file__).parent / "raw"


def generate() -> None:
    rng = np.random.default_rng(SEED)
    fake = Faker(); Faker.seed(SEED)
    OUT.mkdir(parents=True, exist_ok=True)

    # dim_date
    dates = pd.date_range(START, END, freq="D")
    dim_date = pd.DataFrame({
        "date_id": dates.strftime("%Y%m%d").astype(int),
        "date": dates,
        "year": dates.year,
        "quarter": dates.to_period("Q").astype(str),
        "month": dates.month,
        "month_name": dates.strftime("%b"),
        "day_of_week": dates.strftime("%a"),
        "is_weekend": dates.dayofweek >= 5,
    })

    # dim_product
    segs = ["Premium", "Standard", "Economy"]
    cats = ["Electronics", "Apparel", "Home", "Beauty", "Sports", "Books"]
    dim_product = pd.DataFrame({
        "product_id": [f"P{str(i).zfill(4)}" for i in range(1, N_PRODUCTS + 1)],
        "product_name": [fake.unique.bothify(text="SKU-####-???").upper() for _ in range(N_PRODUCTS)],
        "category": rng.choice(cats, N_PRODUCTS),
        "segment": rng.choice(segs, N_PRODUCTS, p=[0.2, 0.5, 0.3]),
        "list_price": np.round(rng.uniform(100, 6000, N_PRODUCTS), 2),
        "standard_cost": 0.0,
    })
    dim_product["standard_cost"] = np.round(dim_product["list_price"] * rng.uniform(0.45, 0.75, N_PRODUCTS), 2)

    # dim_region
    country_regions = [
        ("IN", "North"), ("IN", "South"), ("IN", "East"), ("IN", "West"),
        ("US", "East"), ("US", "West"), ("US", "Central"),
        ("UK", "London"), ("UK", "North"),
        ("DE", "Berlin"), ("AU", "Sydney"), ("CA", "Toronto"),
    ][:N_REGIONS]
    dim_region = pd.DataFrame({
        "region_id": range(1, len(country_regions) + 1),
        "country": [c for c, _ in country_regions],
        "region": [r for _, r in country_regions],
    })

    # fact_sales
    dd = rng.integers(0, len(dates), N_ORDERS)
    fact = pd.DataFrame({
        "order_id": [f"O{str(i).zfill(7)}" for i in range(1, N_ORDERS + 1)],
        "date_id": dim_date["date_id"].values[dd],
        "product_id": rng.choice(dim_product["product_id"], N_ORDERS),
        "region_id": rng.choice(dim_region["region_id"], N_ORDERS),
        "quantity": rng.choice([1, 1, 2, 2, 3, 4, 5, 6], N_ORDERS),
        "discount_pct": rng.choice([0, 0, 0, 5, 10, 15, 20], N_ORDERS),
    })

    dim_date.to_csv(OUT / "dim_date.csv", index=False)
    dim_product.to_csv(OUT / "dim_product.csv", index=False)
    dim_region.to_csv(OUT / "dim_region.csv", index=False)
    fact.to_csv(OUT / "fact_sales.csv", index=False)
    print(f"Wrote star schema: {len(dim_date):,} dim_date, {len(dim_product):,} dim_product, "
          f"{len(dim_region):,} dim_region, {len(fact):,} fact_sales rows to {OUT}")


if __name__ == "__main__":
    generate()
