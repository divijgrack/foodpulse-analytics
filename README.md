# FoodPulse | Food Delivery & Restaurant Analytics

## Live Dashboard

[Launch FoodPulse Dashboard](https://foodpulse-analytics.streamlit.app)


FoodPulse is an end-to-end analytics portfolio project built on synthetic food delivery data. It turns generated records into cleaned datasets, a relational MariaDB database, SQL analyses, Python visualizations, and an interactive Streamlit dashboard.

## Business questions

- How many orders are delivered or cancelled, and how much revenue do delivered orders generate?
- Which cities, restaurants, menu items, and categories lead by revenue or sales?
- How do order activity and revenue change over time?
- How do delivery times vary with distance and partner?
- What do customer spending, reviews, payment methods, and discounts reveal about the data?

## Project workflow

| Phase | Work | Status |
|---|---|---|
| 1 | Generate synthetic data | Complete |
| 2 | Clean, validate, and export data | Complete |
| 3 | Create MariaDB tables and load cleaned records | Complete |
| 4 | Analyze business questions with SQL | Queries complete |
| 5 | Explore and visualize data in Python | Complete |
| 6 | Build the interactive Streamlit dashboard | Implemented |
| 7 | Document and prepare for deployment | Documentation prepared |

## Technology

Python, Pandas, NumPy, Faker, Jupyter, Matplotlib, MariaDB, SQL, SQLAlchemy, PyMySQL, Streamlit, and Altair.

## Repository layout

~~~text
data/cleaned/                 Cleaned CSV datasets
notebooks/01_data_generation.ipynb
notebooks/02_cleaning.ipynb
notebooks/03_exploratory_analysis.ipynb
sql/01_schema.sql             Relational schema
sql/02_analysis.sql           Business analysis queries
scripts/load_data.py          CSV-to-MariaDB loader
dashboard/app.py              Streamlit entrypoint
dashboard/data_access.py      MariaDB and snapshot data loading
dashboard/data/               Compressed synthetic dashboard snapshot
dashboard/export_snapshot.py Rebuilds the dashboard snapshot
dashboard/README.md           Dashboard usage and deployment guide
requirements.txt              Dashboard dependencies
~~~

## Run the dashboard locally

From the project root, use the existing virtual environment or create one with Python 3.12 or newer.

~~~bash
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python -m streamlit run dashboard/app.py
~~~

The dashboard offers the bundled synthetic snapshot and MariaDB as data sources. It defaults to MariaDB when the existing database settings are present. Select Bundled snapshot in the sidebar to run without a database.

For notebook work, install the additional packages and open Jupyter.

~~~bash
./.venv/bin/python -m pip install jupyterlab matplotlib numpy Faker
./.venv/bin/python -m jupyterlab
~~~

## Key findings

The cleaned synthetic dataset contains 70,000 orders. Of these, 65,896 were delivered and 4,104 were cancelled, giving a 94.14% delivery success rate.

Delivered order revenue totals 39,363,534.08, with an average delivered order value of 597.36. Ahmedabad leads restaurant cities by delivered revenue, and Chanda Group Kitchen leads restaurants. August 2025 has the highest monthly delivered revenue.

Main Course leads menu categories by item revenue. Deliveries under 2 km average 36.87 minutes, compared with 70.14 minutes for deliveries of 10 km or more.

All cancellations in this dataset fall in the no-discount group. The pattern does not establish that discounts prevent cancellations.

## Dashboard and deployment

The dashboard includes Overview, Restaurants, Menu, Deliveries, and Customers & reviews pages. Shared filters cover order dates, restaurant city, restaurant, and payment method. The overview also supports a filtered order CSV download.

See [the dashboard guide](dashboard/README.md) for data source behavior, metric definitions, and Streamlit Community Cloud deployment steps. The hosted snapshot can run without a MariaDB instance.

## Data and interpretation

The eight tables are customers, restaurants, delivery_partners, menu_items, orders, order_items, deliveries, and reviews. Relationships are defined in the SQL schema. Delivered revenue uses order totals, while menu revenue uses quantity times item price and does not allocate order discounts to items.

This is a synthetic portfolio dataset. Findings illustrate analytical methods and do not establish real market behavior or causal effects.

## Dashboard Preview

![FoodPulse Dashboard](images/dashboard-overview.png)
