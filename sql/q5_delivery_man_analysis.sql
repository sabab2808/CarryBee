WITH dataset_bounds AS (
    SELECT MAX(order_delivery_date)::date AS max_delivery_day FROM orders
),
delivery_man_metrics AS (
    SELECT
        d.id AS delivery_man_id,
        d.name AS delivery_man_name,
        d.working_area,
        (b.max_delivery_day - d.joining_date::date) AS tenure_days,
        COUNT(o.order_id) AS total_orders,
        COUNT(o.order_id) FILTER (WHERE o.order_status = 'Return') AS returned_orders
    FROM delivery_men d
    CROSS JOIN dataset_bounds b
    LEFT JOIN orders o ON o.delivery_man_id = d.id
    GROUP BY d.id, d.name, d.working_area, d.joining_date, b.max_delivery_day
)
SELECT
    delivery_man_id,
    delivery_man_name,
    working_area,
    tenure_days,
    total_orders,
    returned_orders,
    ROUND(100.0 * returned_orders / NULLIF(total_orders, 0), 2) AS return_ratio
FROM delivery_man_metrics
WHERE tenure_days > 30
  AND 100.0 * returned_orders / NULLIF(total_orders, 0) > 20
ORDER BY return_ratio DESC, delivery_man_id;
