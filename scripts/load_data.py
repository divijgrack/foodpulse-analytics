import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import URL


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CLEANED_DATA_DIR = PROJECT_ROOT / "data" / "cleaned"

TABLE_LOAD_ORDER = [
    "customers",
    "restaurants",
    "delivery_partners",
    "menu_items",
    "orders",
    "order_items",
    "deliveries",
    "reviews",
]

DATE_COLUMNS = {
    "customers": ["signup_date"],
    "restaurants": ["join_date"],
    "delivery_partners": ["join_date"],
    "orders": ["order_time"],
    "deliveries": ["pickup_time", "delivered_time"],
    "reviews": ["review_date"],
}

if not CLEANED_DATA_DIR.exists():
    raise FileNotFoundError(f"Cleaned data folder not found: {CLEANED_DATA_DIR}")

csv_paths = {
    path.stem: path
    for path in CLEANED_DATA_DIR.glob("*.csv")
}

missing_files = sorted(set(TABLE_LOAD_ORDER) - set(csv_paths))
if missing_files:
    raise FileNotFoundError(f"Missing cleaned CSV files: {missing_files}")

load_dotenv(PROJECT_ROOT / ".env")

required_vars = ["DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD"]
missing_vars = [name for name in required_vars if not os.getenv(name)]

if missing_vars:
    raise ValueError(f"Missing settings in .env: {', '.join(missing_vars)}")

database_name = os.getenv("DB_NAME")

database_url = URL.create(
    "mysql+pymysql",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT")),
    database=database_name,
)

engine = create_engine(database_url, pool_pre_ping=True)

with engine.connect() as connection:
    current_database = connection.execute(
        text("SELECT DATABASE()")
    ).scalar_one()
    print("Connected to MariaDB database:", current_database)

schema_inspector = inspect(engine)

for table_name in TABLE_LOAD_ORDER:
    csv_columns = pd.read_csv(csv_paths[table_name], nrows=0).columns.tolist()
    sql_columns = [
        column["name"]
        for column in schema_inspector.get_columns(
            table_name,
            schema=database_name,
        )
    ]

    if set(csv_columns) != set(sql_columns):
        missing_in_sql = sorted(set(csv_columns) - set(sql_columns))
        extra_in_sql = sorted(set(sql_columns) - set(csv_columns))
        raise ValueError(
            f"Column mismatch for {table_name}: "
            f"missing in SQL={missing_in_sql}, extra in SQL={extra_in_sql}"
        )

loaded_counts = {}

with engine.begin() as connection:
    nonempty_tables = []

    for table_name in TABLE_LOAD_ORDER:
        row_count = connection.execute(
            text(f"SELECT COUNT(*) FROM `{table_name}`")
        ).scalar_one()

        if row_count > 0:
            nonempty_tables.append(f"{table_name} ({row_count} rows)")

    if nonempty_tables:
        raise RuntimeError(
            "Stopped to avoid duplicate inserts. These tables are not empty: "
            + ", ".join(nonempty_tables)
        )

    for table_name in TABLE_LOAD_ORDER:
        parse_dates = DATE_COLUMNS.get(table_name, [])
        dataframe = pd.read_csv(
            csv_paths[table_name],
            parse_dates=parse_dates,
        )

        dataframe.to_sql(
            name=table_name,
            con=connection,
            schema=database_name,
            if_exists="append",
            index=False,
            chunksize=1000,
            method="multi",
        )

        loaded_counts[table_name] = len(dataframe)

with engine.connect() as connection:
    for table_name in TABLE_LOAD_ORDER:
        database_rows = connection.execute(
            text(f"SELECT COUNT(*) FROM `{table_name}`")
        ).scalar_one()

        if database_rows != loaded_counts[table_name]:
            raise RuntimeError(
                f"Row count mismatch for {table_name}: "
                f"CSV={loaded_counts[table_name]}, database={database_rows}"
            )

        print(f"{table_name}: {database_rows:,} rows loaded")

engine.dispose()