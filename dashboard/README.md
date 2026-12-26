# FoodPulse dashboard

An interactive Streamlit dashboard for the FoodPulse food delivery analytics project.

## Run locally

From the project root, install the dashboard dependencies and start the app.

~~~bash
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python -m streamlit run dashboard/app.py
~~~

The dashboard opens in your browser. Stop it with Ctrl+C in the terminal.

## Explore

Use the sidebar to switch between Overview, Restaurants, Menu, Deliveries, and Customers & reviews. The order date, restaurant city, restaurant, and payment filters apply across pages. Hover over charts for values. Overview includes a CSV download of the matching orders.

## Data sources

The bundled snapshot contains synthetic analytical fields from the cleaned datasets. It works without a database and is the default when MariaDB settings are absent.

When the existing project database settings are available, the app defaults to MariaDB. You can also choose either source in the sidebar. The app reads the existing DB_HOST, DB_PORT, DB_NAME, DB_USER, and DB_PASSWORD settings from the project environment or its .env file. Set FOODPULSE_DATA_SOURCE to snapshot or mariadb to choose a default explicitly. Refresh data clears the five-minute app cache.

To rebuild the bundled snapshot after updating the cleaned CSVs, run

~~~bash
./.venv/bin/python dashboard/export_snapshot.py
~~~

The snapshot contains only the fields used by the app. It excludes customer names and review text.

## Deploy to Streamlit Community Cloud

1. Put the dashboard files, the root requirements.txt, and the root .streamlit/config.toml in your GitHub repository.
2. In Streamlit Community Cloud, create an app and select your repository and branch.
3. Set the entrypoint to dashboard/app.py.
4. Deploy. The bundled snapshot works on the hosted app without a local MariaDB connection.

For a live database deployment, the hosting environment must have access to the MariaDB instance and the same database settings available to the app. A database on your laptop's localhost is not reachable from the cloud app. The snapshot is the default when no database settings are present.

## Metric definitions

- Total orders counts all orders in the current selection.
- Delivered revenue sums total_amount for delivered orders.
- Average delivered order value averages total_amount for delivered orders.
- Cancellation rate divides cancelled orders by all selected orders.
- Menu revenue sums quantity times item price for delivered orders. Order discounts are not allocated to individual items.
- Delivery time uses the recorded delivery_minutes field.
- Repeat customers have at least two delivered orders in the selected period.
- Ratings use reviews linked to orders in the selection.

Figures describe the selected data. The bundled data is synthetic.
