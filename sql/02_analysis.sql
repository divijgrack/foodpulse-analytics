-- Overall order counts and delivered-order revenue metrics

SELECT
    COUNT(*) AS total_orders,
    SUM(CASE WHEN status = 'delivered' THEN 1 ELSE 0 END) AS delivered_orders,
    SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled_orders,
    ROUND(
        SUM(CASE WHEN status = 'delivered' THEN total_amount ELSE 0 END),
        2
    ) AS delivered_revenue,
    ROUND(
        AVG(CASE WHEN status = 'delivered' THEN total_amount END),
        2
    ) AS avg_delivered_order_value
FROM orders;

-- Delivered revenue by month

SELECT
    DATE_FORMAT(order_time, '%Y-%m') AS order_month,
    COUNT(*) AS total_orders,
    SUM(CASE WHEN status = 'delivered' THEN 1 ELSE 0 END) AS delivered_orders,
    SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled_orders,
    ROUND(
        SUM(CASE WHEN status = 'delivered' THEN total_amount ELSE 0 END),
        2
    ) AS delivered_revenue,
    ROUND(
        AVG(CASE WHEN status = 'delivered' THEN total_amount END),
        2
    ) AS avg_delivered_order_value
FROM orders
GROUP BY DATE_FORMAT(order_time, '%Y-%m')
ORDER BY order_month;

-- Performance by city.

SELECT
    r.city,
    COUNT(*) AS total_orders,
    SUM(CASE WHEN o.status = 'delivered' THEN 1 ELSE 0 END) AS delivered_orders,
    SUM(CASE WHEN o.status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled_orders,
    ROUND(
        100.0 * SUM(CASE WHEN o.status = 'cancelled' THEN 1 ELSE 0 END)
        / COUNT(*),
        1
    ) AS cancellation_rate_pct,
    ROUND(
        SUM(CASE WHEN o.status = 'delivered' THEN o.total_amount ELSE 0 END),
        2
    ) AS delivered_revenue
FROM orders AS o
JOIN restaurants AS r
    ON o.restaurant_id = r.restaurant_id
GROUP BY r.city
ORDER BY delivered_revenue DESC;

-- Top 10 restaurants by delivered revenue

SELECT
    r.restaurant_id,
    r.name AS restaurant_name,
    r.city,
    r.avg_rating,
    COUNT(CASE WHEN o.status = 'delivered' THEN 1 END) AS delivered_orders,
    ROUND(
        SUM(CASE WHEN o.status = 'delivered' THEN o.total_amount ELSE 0 END),
        2
    ) AS delivered_revenue,
    ROUND(
        AVG(CASE WHEN o.status = 'delivered' THEN o.total_amount END),
        2
    ) AS avg_delivered_order_value
FROM restaurants AS r
LEFT JOIN orders AS o
    ON r.restaurant_id = o.restaurant_id
GROUP BY
    r.restaurant_id,
    r.name,
    r.city,
    r.avg_rating
ORDER BY delivered_revenue DESC
LIMIT 10;

-- Monthly order and revenue trends.

SELECT
    DATE_FORMAT(order_time, '%Y-%m') AS order_month,
    COUNT(*) AS total_orders,
    SUM(CASE WHEN status = 'delivered' THEN 1 ELSE 0 END) AS delivered_orders,
    SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled_orders,
    ROUND(
        SUM(CASE WHEN status = 'delivered' THEN total_amount ELSE 0 END),
        2
    ) AS delivered_revenue
FROM orders
GROUP BY DATE_FORMAT(order_time, '%Y-%m')
ORDER BY order_month;

-- Compare delivery partner performance

SELECT
    dp.partner_id,
    dp.name AS partner_name,
    COUNT(d.delivery_id) AS completed_deliveries,
    ROUND(AVG(d.delivery_minutes), 1) AS avg_delivery_minutes,
    ROUND(AVG(d.distance_km), 2) AS avg_distance_km
FROM delivery_partners AS dp
JOIN orders AS o
    ON dp.partner_id = o.partner_id
JOIN deliveries AS d
    ON o.order_id = d.order_id
GROUP BY
    dp.partner_id,
    dp.name
ORDER BY avg_delivery_minutes DESC;

-- Top 10 best-selling menu items

SELECT
    m.item_id,
    m.item_name,
    m.category,
    SUM(oi.quantity) AS units_sold,
    COUNT(DISTINCT oi.order_id) AS orders_containing_item,
    ROUND(SUM(oi.quantity * oi.price), 2) AS item_revenue
FROM order_items AS oi
JOIN orders AS o
    ON oi.order_id = o.order_id
JOIN menu_items AS m
    ON oi.item_id = m.item_id
WHERE o.status = 'delivered'
GROUP BY
    m.item_id,
    m.item_name,
    m.category
ORDER BY units_sold DESC
LIMIT 10;

-- Repeat customers with the highest delivered-order spend.

SELECT
    c.customer_id,
    c.name AS customer_name,
    c.city,
    COUNT(o.order_id) AS delivered_orders,
    ROUND(SUM(o.total_amount), 2) AS delivered_spend,
    ROUND(AVG(o.total_amount), 2) AS avg_order_value
FROM customers AS c
JOIN orders AS o
    ON c.customer_id = o.customer_id
WHERE o.status = 'delivered'
GROUP BY
    c.customer_id,
    c.name,
    c.city
HAVING COUNT(o.order_id) >= 2
ORDER BY delivered_spend DESC
LIMIT 10;

-- Cancellation rates by payment method.

SELECT
    payment_method,
    COUNT(*) AS total_orders,
    SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled_orders,
    ROUND(
        100.0 * SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END)
        / COUNT(*),
        2
    ) AS cancellation_rate_pct
FROM orders
GROUP BY payment_method
ORDER BY cancellation_rate_pct DESC;

-- Lowest average customer ratings

SELECT
    r.restaurant_id,
    r.name AS restaurant_name,
    r.city,
    COUNT(rv.review_id) AS review_count,
    ROUND(AVG(rv.rating), 2) AS avg_customer_rating,
    SUM(CASE WHEN rv.rating <= 2 THEN 1 ELSE 0 END) AS low_rating_reviews
FROM restaurants AS r
JOIN orders AS o
    ON r.restaurant_id = o.restaurant_id
JOIN reviews AS rv
    ON o.order_id = rv.order_id
GROUP BY
    r.restaurant_id,
    r.name,
    r.city
HAVING COUNT(rv.review_id) >= 10
ORDER BY avg_customer_rating ASC;

-- Delivery time varies with distance

SELECT
    CASE
        WHEN distance_km < 2 THEN '0–2 km'
        WHEN distance_km < 5 THEN '2–5 km'
        WHEN distance_km < 10 THEN '5–10 km'
        ELSE '10+ km'
    END AS distance_band,
    COUNT(*) AS deliveries,
    ROUND(AVG(distance_km), 2) AS avg_distance_km,
    ROUND(AVG(delivery_minutes), 1) AS avg_delivery_minutes
FROM deliveries
GROUP BY
    CASE
        WHEN distance_km < 2 THEN '0–2 km'
        WHEN distance_km < 5 THEN '2–5 km'
        WHEN distance_km < 10 THEN '5–10 km'
        ELSE '10+ km'
    END
ORDER BY MIN(distance_km);

-- Sales by menu category

SELECT
    m.category,
    COUNT(DISTINCT oi.order_id) AS orders_with_category,
    SUM(oi.quantity) AS units_sold,
    ROUND(SUM(oi.quantity * oi.price), 2) AS category_revenue
FROM order_items AS oi
JOIN orders AS o
    ON oi.order_id = o.order_id
JOIN menu_items AS m
    ON oi.item_id = m.item_id
WHERE o.status = 'delivered'
GROUP BY m.category
ORDER BY category_revenue DESC;

-- Comparing orders with and without a discount

SELECT
    CASE
        WHEN discount > 0 THEN 'Discount applied'
        ELSE 'No discount'
    END AS discount_group,
    COUNT(*) AS total_orders,
    SUM(CASE WHEN status = 'delivered' THEN 1 ELSE 0 END) AS delivered_orders,
    SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled_orders,
    ROUND(AVG(total_amount), 2) AS avg_order_amount,
    ROUND(
        AVG(CASE WHEN status = 'delivered' THEN total_amount END),
        2
    ) AS avg_delivered_order_value
FROM orders
GROUP BY
    CASE
        WHEN discount > 0 THEN 'Discount applied'
        ELSE 'No discount'
    END;
    
