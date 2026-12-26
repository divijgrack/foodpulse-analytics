
import altair as alt
import pandas as pd
import streamlit as st

from data_access import default_source, load_dataset

st.set_page_config(page_title="FoodPulse Analytics", page_icon="🍽️", layout="wide")

TEAL = "#087F8C"
BLUE = "#3976A8"
ORANGE = "#E18A45"
INK = "#17324D"

st.markdown(
    """
    <style>
    .block-container {padding-top: 2rem; padding-bottom: 2.5rem; max-width: 1500px;}
    .fp-hero {background: linear-gradient(115deg, #12324b 0%, #087f8c 100%);
      border-radius: 20px; padding: 26px 30px; color: white; margin-bottom: 20px;}
    .fp-hero .eyebrow {font-size: 0.72rem; font-weight: 700; letter-spacing: 0.16em;
      text-transform: uppercase; opacity: 0.85;}
    .fp-hero h1 {font-size: clamp(1.8rem, 3vw, 2.8rem); margin: 5px 0; color: white;}
    .fp-hero p {margin: 0; color: #e5f4f5; font-size: 1rem;}
    .fp-brand {font-weight: 800; color: #087f8c; font-size: 1.65rem; line-height: 1.2;}
    .fp-sub {font-size: 0.82rem; color: #52677a; margin-bottom: 18px;}
    [data-testid="stMetric"] {background: white; border: 1px solid #dce5eb;
      border-radius: 14px; padding: 14px 16px; min-height: 105px;}
    [data-testid="stMetricValue"] {color: #17324d; font-weight: 700;}
    [data-testid="stSidebar"] {border-right: 1px solid #dce5eb;}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(ttl=300, show_spinner=False)
def get_tables(source: str) -> dict[str, pd.DataFrame]:
    return load_dataset(source)


def hero(title: str, subtitle: str) -> None:
    # Titles and subtitles are fixed strings from the page definitions below.
    st.markdown(
        f'<div class="fp-hero"><div class="eyebrow">FoodPulse / Analytics</div>'
        f"<h1>{title}</h1><p>{subtitle}</p></div>",
        unsafe_allow_html=True,
    )


def bar_chart(
    frame: pd.DataFrame, label: str, value: str, label_title: str, value_title: str,
    *, horizontal: bool = False, color: str = TEAL, percent: bool = False,
) -> None:
    if frame.empty:
        st.info("No data is available for this chart with the current filters.")
        return
    fmt = ".2f" if percent else ",.2f"
    tooltips = [
        alt.Tooltip(f"{label}:N", title=label_title),
        alt.Tooltip(f"{value}:Q", title=value_title, format=fmt),
    ]
    base = alt.Chart(frame).mark_bar(color=color, cornerRadius=4)
    if horizontal:
        chart = base.encode(
            x=alt.X(f"{value}:Q", title=value_title, axis=alt.Axis(format="~s")),
            y=alt.Y(f"{label}:N", title=None, sort=frame[label].tolist()),
            tooltip=tooltips,
        )
        height = max(230, min(460, len(frame) * 34))
    else:
        chart = base.encode(
            x=alt.X(f"{label}:N", title=label_title, sort=frame[label].tolist(),
                    axis=alt.Axis(labelAngle=-25)),
            y=alt.Y(f"{value}:Q", title=value_title, axis=alt.Axis(format="~s")),
            tooltip=tooltips,
        )
        height = 300
    st.altair_chart(chart.properties(height=height), width="stretch")


def monthly_chart(frame: pd.DataFrame) -> None:
    if frame.empty:
        st.info("No delivered orders in this selection.")
        return
    chart = alt.Chart(frame).mark_line(color=TEAL, point=True, strokeWidth=3).encode(
        x=alt.X("month:T", title="Month", axis=alt.Axis(format="%b %Y")),
        y=alt.Y("revenue:Q", title="Delivered revenue", axis=alt.Axis(format="~s")),
        tooltip=[
            alt.Tooltip("month:T", title="Month", format="%b %Y"),
            alt.Tooltip("revenue:Q", title="Revenue", format=",.2f"),
        ],
    )
    st.altair_chart(chart.properties(height=310), width="stretch")


def show_table(frame: pd.DataFrame) -> None:
    if frame.empty:
        st.info("No rows match the current filters.")
    else:
        st.dataframe(frame.reset_index(drop=True), hide_index=True, width="stretch")


PAGES = {
    "Overview": "Order activity, revenue trends and market performance.",
    "Restaurants": "Compare restaurant revenue and customer feedback.",
    "Menu": "Explore category sales and the most popular menu items.",
    "Deliveries": "Understand delivery times, distance and partner performance.",
    "Customers & reviews": "Explore repeat purchasing and customer ratings.",
}

with st.sidebar:
    st.markdown('<div class="fp-brand">🍽️ FoodPulse</div>', unsafe_allow_html=True)
    st.markdown('<div class="fp-sub">Food delivery analytics</div>', unsafe_allow_html=True)
    page = st.radio("Workspace", list(PAGES))
    st.divider()
    source = st.selectbox(
        "Data source", ["snapshot", "mariadb"],
        index=0 if default_source() == "snapshot" else 1,
        format_func=lambda value: {"snapshot": "Bundled snapshot", "mariadb": "MariaDB"}[value],
    )
    if st.button("Refresh data", width="stretch"):
        get_tables.clear()
        st.rerun()

try:
    with st.spinner("Loading FoodPulse data..."):
        tables = get_tables(source)
except Exception:
    st.error(
        "The selected data source could not be loaded. Choose the bundled snapshot "
        "in the sidebar or check the MariaDB connection settings."
    )
    st.stop()

orders = tables["orders"]
restaurants = tables["restaurants"]
if orders.empty or orders["order_time"].isna().all():
    st.warning("The selected source has no dated orders to display.")
    st.stop()

first_date = orders["order_time"].min().date()
last_date = orders["order_time"].max().date()
with st.sidebar:
    st.subheader("Filters")
    dates = st.date_input("Order date range", value=(first_date, last_date),
                          min_value=first_date, max_value=last_date)
    city = st.selectbox("Restaurant city", ["All cities", *sorted(restaurants["city"].dropna().unique())])
    city_restaurants = restaurants if city == "All cities" else restaurants[restaurants["city"] == city]
    restaurant_names = {
        int(row.restaurant_id): f"{row.name} · {int(row.restaurant_id)}"
        for row in city_restaurants.itertuples()
    }
    restaurant_id = st.selectbox(
        "Restaurant", [None, *sorted(restaurant_names)],
        format_func=lambda value: "All restaurants" if value is None else restaurant_names[value],
    )
    payment = st.selectbox(
        "Payment method", ["All methods", *sorted(orders["payment_method"].dropna().unique())]
    )
    st.caption("Filters apply to orders and their related records.")

if len(dates) != 2:
    st.info("Select both a start date and an end date to continue.")
    st.stop()

start, end = dates
enriched = orders.merge(
    restaurants[["restaurant_id", "name", "city", "cuisine"]].rename(
        columns={"name": "restaurant_name", "city": "restaurant_city"}
    ),
    on="restaurant_id", how="left", validate="many_to_one",
)
mask = (
    enriched["order_time"].ge(pd.Timestamp(start))
    & enriched["order_time"].lt(pd.Timestamp(end) + pd.Timedelta(days=1))
)
if city != "All cities":
    mask &= enriched["restaurant_city"].eq(city)
if restaurant_id is not None:
    mask &= enriched["restaurant_id"].eq(restaurant_id)
if payment != "All methods":
    mask &= enriched["payment_method"].eq(payment)
selected = enriched.loc[mask].copy()
delivered = selected[selected["status"].eq("delivered")].copy()

hero(page, PAGES[page])
st.caption(
    f"{start:%d %b %Y} – {end:%d %b %Y} · "
    f"{'MariaDB' if source == 'mariadb' else 'Synthetic snapshot'} · {len(selected):,} orders in selection"
)
if selected.empty:
    st.info("No orders match these filters. Adjust the date range or selections in the sidebar.")
    st.stop()

total = len(selected)
cancelled = int(selected["status"].eq("cancelled").sum())
revenue = float(delivered["total_amount"].sum())
average = float(delivered["total_amount"].mean()) if len(delivered) else 0.0

if page == "Overview":
    kpis = st.columns(4)
    kpis[0].metric("Total orders", f"{total:,}")
    kpis[1].metric("Delivered revenue", f"{revenue:,.2f}")
    kpis[2].metric("Avg. delivered order", f"{average:,.2f}" if len(delivered) else "—")
    kpis[3].metric("Cancellation rate", f"{100 * cancelled / total:.2f}%")
    left, right = st.columns([1.6, 1])
    with left, st.container(border=True):
        st.subheader("Monthly revenue")
        st.caption("Sum of order totals for delivered orders.")
        monthly = (
            delivered.assign(month=delivered["order_time"].dt.to_period("M").dt.to_timestamp())
            .groupby("month", as_index=False)["total_amount"].sum()
            .rename(columns={"total_amount": "revenue"})
        )
        monthly_chart(monthly)
    with right, st.container(border=True):
        st.subheader("Revenue by city")
        st.caption("Top 10 restaurant cities by delivered revenue.")
        cities = (
            delivered.groupby("restaurant_city", as_index=False)["total_amount"].sum()
            .rename(columns={"restaurant_city": "city", "total_amount": "revenue"})
            .sort_values("revenue", ascending=False).head(10)
        )
        bar_chart(cities, "city", "revenue", "City", "Delivered revenue", horizontal=True)
    with st.container(border=True):
        st.subheader("Cancellation rate by payment method")
        payment_rates = (
            selected.assign(cancelled=selected["status"].eq("cancelled"))
            .groupby("payment_method", as_index=False)["cancelled"].mean()
            .rename(columns={"cancelled": "rate"})
            .sort_values("rate", ascending=False)
        )
        payment_rates["rate"] *= 100
        bar_chart(payment_rates, "payment_method", "rate", "Payment method", "Cancellation rate (%)",
                  horizontal=True, color=ORANGE, percent=True)
    with st.container(border=True):
        st.subheader("Discount comparison")
        discount_summary = (
            selected.assign(
                discount_group=selected["discount"].gt(0).map(
                    {True: "Discount applied", False: "No discount"}
                ),
                cancelled=selected["status"].eq("cancelled"),
            )
            .groupby("discount_group", as_index=False)
            .agg(orders=("order_id", "size"), cancelled=("cancelled", "sum"))
        )
        discount_summary["cancellation_rate_pct"] = (
            100 * discount_summary["cancelled"] / discount_summary["orders"]
        ).round(2)
        st.caption("Observed cancellation rates by discount group.")
        show_table(discount_summary)
    with st.expander("Order details and export"):
        detail = selected[
            ["order_id", "order_time", "restaurant_name", "restaurant_city", "status",
             "total_amount", "payment_method"]
        ].sort_values("order_time", ascending=False)
        show_table(detail.head(200))
        st.caption("Showing up to 200 rows. The download includes all matching orders.")
        st.download_button("Download filtered orders", detail.to_csv(index=False).encode("utf-8"),
                           file_name="foodpulse_filtered_orders.csv", mime="text/csv")

elif page == "Restaurants":
    reviews = tables["reviews"].merge(
        selected[["order_id", "restaurant_id"]], on="order_id", how="inner", validate="many_to_one"
    )
    performance = (
        delivered.groupby(["restaurant_id", "restaurant_name", "restaurant_city"], as_index=False)
        .agg(delivered_orders=("order_id", "size"), revenue=("total_amount", "sum"))
    )
    ratings = reviews.groupby("restaurant_id", as_index=False).agg(
        review_count=("review_id", "size"), avg_rating=("rating", "mean")
    )
    performance = performance.merge(ratings, on="restaurant_id", how="left")
    performance["review_count"] = performance["review_count"].fillna(0).astype(int)
    performance["label"] = performance["restaurant_name"] + " · " + performance["restaurant_id"].astype(str)
    with st.container(border=True):
        st.subheader("Top restaurants by revenue")
        top = performance.sort_values("revenue", ascending=False).head(10)
        bar_chart(top, "label", "revenue", "Restaurant", "Delivered revenue", horizontal=True)
    with st.container(border=True):
        st.subheader("Restaurant performance")
        st.caption("Ratings reflect reviews attached to orders in the current selection.")
        show_table(performance.drop(columns="label").sort_values("revenue", ascending=False).round(2))

elif page == "Menu":
    items = (
        tables["order_items"]
        .merge(delivered[["order_id"]], on="order_id", how="inner", validate="many_to_one")
        .merge(tables["menu_items"][["item_id", "item_name", "category"]],
               on="item_id", how="inner", validate="many_to_one")
    )
    items["item_revenue"] = items["quantity"] * items["price"]
    categories = (
        items.groupby("category", as_index=False)
        .agg(units=("quantity", "sum"), revenue=("item_revenue", "sum"))
        .sort_values("revenue", ascending=False)
    )
    a, b = st.columns(2)
    a.metric("Units sold", f"{int(items['quantity'].sum()):,}")
    b.metric("Item revenue", f"{items['item_revenue'].sum():,.2f}")
    with st.container(border=True):
        st.subheader("Revenue by category")
        st.caption("Quantity × item price for delivered orders. Order discounts are not allocated to items.")
        bar_chart(categories, "category", "revenue", "Category", "Item revenue", color=BLUE)
    with st.container(border=True):
        st.subheader("Best-selling menu items")
        top = (
            items.groupby(["item_id", "item_name"], as_index=False)
            .agg(units=("quantity", "sum"), revenue=("item_revenue", "sum"))
            .sort_values("units", ascending=False).head(10)
        )
        top["label"] = top["item_name"] + " · " + top["item_id"].astype(str)
        bar_chart(top, "label", "units", "Menu item", "Units sold", horizontal=True, color=TEAL)
        show_table(top.drop(columns="label").round(2))

elif page == "Deliveries":
    deliveries = tables["deliveries"].merge(
        delivered[["order_id", "partner_id"]], on="order_id", how="inner", validate="many_to_one"
    )
    if deliveries.empty:
        st.info("No completed deliveries match the current filters.")
        st.stop()
    a, b, c = st.columns(3)
    a.metric("Completed deliveries", f"{len(deliveries):,}")
    b.metric("Avg. delivery time", f"{deliveries['delivery_minutes'].mean():.1f} min")
    c.metric("Avg. distance", f"{deliveries['distance_km'].mean():.2f} km")
    deliveries["band"] = pd.cut(
        deliveries["distance_km"], bins=[0, 2, 5, 10, float("inf")],
        labels=["0–<2 km", "2–<5 km", "5–<10 km", "10+ km"], right=False,
    )
    bands = (
        deliveries.groupby("band", observed=True, as_index=False)["delivery_minutes"].mean()
    )
    bands["band"] = bands["band"].astype(str)
    with st.container(border=True):
        st.subheader("Delivery time by distance")
        bar_chart(bands, "band", "delivery_minutes", "Distance", "Average minutes", color=ORANGE)
    partners = (
        deliveries.groupby("partner_id", as_index=False)
        .agg(deliveries=("delivery_id", "size"), avg_minutes=("delivery_minutes", "mean"),
             avg_km=("distance_km", "mean"))
        .merge(tables["delivery_partners"][["partner_id", "name"]], on="partner_id",
               how="left", validate="one_to_one")
        .sort_values("avg_minutes", ascending=False)
    )
    with st.container(border=True):
        st.subheader("Partners with longest average times")
        comparison = partners[partners["deliveries"] >= 10].head(10).copy()
        comparison["label"] = comparison["name"] + " · " + comparison["partner_id"].astype(str)
        st.caption("Partners with at least 10 completed deliveries in the selection.")
        bar_chart(comparison, "label", "avg_minutes", "Partner", "Average minutes",
                  horizontal=True, color=ORANGE)
    with st.container(border=True):
        st.subheader("Delivery partner performance")
        st.caption("Average times vary with route distance and order mix.")
        show_table(partners.round(2))

elif page == "Customers & reviews":
    spending = (
        delivered.groupby("customer_id", as_index=False)
        .agg(orders=("order_id", "size"), spend=("total_amount", "sum"))
    )
    repeat = int(spending["orders"].ge(2).sum())
    reviews = tables["reviews"].merge(
        selected[["order_id"]], on="order_id", how="inner", validate="many_to_one"
    )
    a, b, c, d = st.columns(4)
    a.metric("Active customers", f"{len(spending):,}")
    b.metric("Repeat customers", f"{repeat:,}")
    c.metric("Reviews", f"{len(reviews):,}")
    d.metric("Avg. rating", f"{reviews['rating'].mean():.2f} / 5" if len(reviews) else "—")
    with st.container(border=True):
        st.subheader("Rating distribution")
        ratings = (
            reviews.groupby("rating", as_index=False).size()
            .rename(columns={"size": "reviews"})
            .sort_values("rating")
        )
        ratings["rating"] = ratings["rating"].astype(str)
        bar_chart(ratings, "rating", "reviews", "Rating", "Reviews", color=BLUE)
    with st.container(border=True):
        st.subheader("Customer activity")
        st.caption("Repeat customers have at least two delivered orders in the selected period.")
        activity = pd.DataFrame({
            "customer_type": ["One delivered order", "Repeat customer"],
            "customers": [len(spending) - repeat, repeat],
        })
        bar_chart(activity, "customer_type", "customers", "Customer type", "Customers", color=TEAL)
    with st.container(border=True):
        st.subheader("Customer spending by city")
        customer_city = spending.merge(
            tables["customers"][["customer_id", "city"]], on="customer_id",
            how="left", validate="one_to_one"
        )
        city_spend = (
            customer_city.groupby("city", as_index=False)
            .agg(customers=("customer_id", "size"), spend=("spend", "sum"))
            .sort_values("spend", ascending=False).head(10)
        )
        st.caption("Top customer cities by delivered order spend in the selection.")
        bar_chart(city_spend, "city", "spend", "Customer city", "Delivered spend",
                  horizontal=True, color=BLUE)

st.divider()
st.caption("FoodPulse Analytics · Revenue uses delivered orders unless a chart says otherwise.")
