"""Load star-schema CSVs into SQLite."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
DB_PATH = ROOT / "data" / "bi.db"

TABLES = ["dim_date", "dim_product", "dim_region", "fact_sales"]


def get_engine():
    return create_engine(f"sqlite:///{DB_PATH}")


def load_all() -> None:
    engine = get_engine()
    for t in TABLES:
        csv = RAW / f"{t}.csv"
        if not csv.exists():
            raise FileNotFoundError(f"{csv} missing. Run data/generate_data.py first.")
        parse = ["date"] if t == "dim_date" else None
        df = pd.read_csv(csv, parse_dates=parse)
        df.to_sql(t, engine, if_exists="replace", index=False)
        print(f"Loaded {len(df):,} rows into '{t}'")
    print(f"DB ready at {DB_PATH}")


if __name__ == "__main__":
    load_all()
