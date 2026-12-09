WITH order_metrics AS (
    SELECT
        o.*,
        CASE WHEN LOWER(TRIM(o.pickup_city)) = LOWER(TRIM(o.delivery_city)) THEN 24 ELSE 48 END AS sla_hours,
        EXTRACT(EPOCH FROM (o.order_delivery_date - o.order_pickup_date)) / 3600.0 AS elapsed_hours
    FROM orders o
),
daily AS (
    SELECT
        DATE(order_delivery_date) AS delivery_day,
        COUNT(*) AS total_orders,
        COUNT(*) FILTER (WHERE order_status = 'Return') AS returned_orders
    FROM orders
    GROUP BY DATE(order_delivery_date)
)
SELECT
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE order_status = 'Delivery') / NULLIF(COUNT(*), 0),
        2
    ) AS delivery_success_rate_pct,
    (SELECT ROUND(AVG(100.0 * returned_orders / NULLIF(total_orders, 0)), 2) FROM daily)
        AS daily_average_return_ratio_pct,
    COUNT(*) FILTER (WHERE elapsed_hours > sla_hours) AS sla_breach_count
FROM order_metrics;
