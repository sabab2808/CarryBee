WITH dataset_bounds AS (
    SELECT MAX(order_delivery_date)::date AS max_delivery_day FROM orders
),
last_seven_days AS (
    SELECT o.*
    FROM orders o
    CROSS JOIN dataset_bounds b
    WHERE o.order_delivery_date::date
          BETWEEN b.max_delivery_day - INTERVAL '6 days' AND b.max_delivery_day
),
repeat_customers AS (
    SELECT customer_id, COUNT(*) AS order_count
    FROM last_seven_days
    GROUP BY customer_id
    HAVING COUNT(*) > 1
)
SELECT COUNT(*) AS repeat_customer_count
FROM repeat_customers;

-- Supporting list
WITH dataset_bounds AS (
    SELECT MAX(order_delivery_date)::date AS max_delivery_day FROM orders
),
repeat_customers AS (
    SELECT o.customer_id, COUNT(*) AS order_count
    FROM orders o
    CROSS JOIN dataset_bounds b
    WHERE o.order_delivery_date::date
          BETWEEN b.max_delivery_day - INTERVAL '6 days' AND b.max_delivery_day
    GROUP BY o.customer_id
    HAVING COUNT(*) > 1
)
SELECT r.customer_id, c.name AS customer_name, r.order_count
FROM repeat_customers r
JOIN customers c ON c.id = r.customer_id
ORDER BY r.order_count DESC, r.customer_id;
