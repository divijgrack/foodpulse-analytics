"""Load the same analytical fields from MariaDB or the bundled snapshot."""

import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

DASHBOARD_DIR = Path(__file__).resolve().parent
load_dotenv(DASHBOARD_DIR.parent / ".env")

COLUMNS = {
    "customers": ["customer_id", "city", "signup_date"],
    "restaurants": ["restaurant_id", "name", "city", "cuisine", "avg_rating"],
    "delivery_partners": ["partner_id", "name", "city"],
    "menu_items": ["item_id", "restaurant_id", "item_name", "category"],
    "orders": [
        "order_id", "customer_id", "restaurant_id", "partner_id", "order_time",
        "status", "total_amount", "discount", "payment_method",
    ],
    "order_items": ["order_item_id", "order_id", "item_id", "quantity", "price"],
    "deliveries": ["delivery_id", "order_id", "distance_km", "delivery_minutes"],
    "reviews": ["review_id", "order_id", "rating", "review_date"],
}


def database_configured() -> bool:
    return all(os.getenv(key) for key in ("DB_HOST", "DB_NAME", "DB_USER", "DB_PASSWORD"))


def default_source() -> str:
    selected = os.getenv("FOODPULSE_DATA_SOURCE", "auto").lower()
    if selected in ("snapshot", "mariadb"):
        return selected
    return "mariadb" if database_configured() else "snapshot"


def load_dataset(source: str) -> dict[str, pd.DataFrame]:
    if source == "snapshot":
        tables = {
            table: pd.read_csv(DASHBOARD_DIR / "data" / f"{table}.csv.gz")
            for table in COLUMNS
        }
    elif source == "mariadb":
        if not database_configured():
            raise ValueError("MariaDB settings are incomplete.")
        url = URL.create(
            "mysql+pymysql",
            username=os.environ["DB_USER"],
            password=os.environ["DB_PASSWORD"],
            host=os.environ["DB_HOST"],
            port=int(os.getenv("DB_PORT", "3306")),
            database=os.environ["DB_NAME"],
        )
        engine = create_engine(url, pool_pre_ping=True)
        try:
            with engine.connect() as connection:
                tables = {
                    table: pd.read_sql_query(
                        text(f"SELECT {', '.join(fields)} FROM {table}"), connection
                    )
                    for table, fields in COLUMNS.items()
                }
        finally:
            engine.dispose()
    else:
        raise ValueError("Unknown data source.")

    for table, fields in COLUMNS.items():
        if not set(fields).issubset(tables[table].columns):
            raise ValueError(f"Missing fields in {table}.")
    tables["orders"]["order_time"] = pd.to_datetime(
        tables["orders"]["order_time"], errors="raise"
    )
    return tables
