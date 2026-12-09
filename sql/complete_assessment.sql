-- CarryBee Complete SQL Assessment
-- Executed against PostgreSQL 16

-- ===== q1_delivery_success_sla.sql =====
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


-- ===== q2_repeat_customers.sql =====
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


-- ===== q3_city_mismatch.sql =====
WITH parsed_customers AS (
    SELECT
        id,
        TRIM(SPLIT_PART(address, ',', 3)) AS registered_city
    FROM customers
)
SELECT COUNT(DISTINCT o.customer_id) AS city_mismatch_customer_count
FROM orders o
JOIN parsed_customers c ON c.id = o.customer_id
WHERE LOWER(TRIM(o.delivery_city)) <> LOWER(c.registered_city);


-- ===== q4_top_delivery_men.sql =====
WITH delivered_counts AS (
    SELECT
        o.delivery_city,
        o.delivery_man_id,
        COUNT(*) AS delivered_order_count
    FROM orders o
    WHERE o.order_status = 'Delivery'
    GROUP BY o.delivery_city, o.delivery_man_id
),
ranked AS (
    SELECT
        dc.*,
        ROW_NUMBER() OVER (
            PARTITION BY delivery_city
            ORDER BY delivered_order_count DESC, delivery_man_id ASC
        ) AS city_rank
    FROM delivered_counts dc
)
SELECT
    r.delivery_city,
    r.city_rank,
    r.delivery_man_id,
    d.name AS delivery_man_name,
    d.working_area,
    r.delivered_order_count
FROM ranked r
JOIN delivery_men d ON d.id = r.delivery_man_id
WHERE r.city_rank <= 3
ORDER BY r.delivery_city, r.city_rank;


-- ===== q5_delivery_man_analysis.sql =====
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


-- ===== q6_city_change_analysis.sql =====
WITH city_change_events AS (
    SELECT
        l.order_id,
        TRIM(SPLIT_PART(l.description, 'Reason:', 2)) AS city_change_reason,
        l.log_creation_time,
        l.id,
        ROW_NUMBER() OVER (
            PARTITION BY l.order_id
            ORDER BY l.log_creation_time, l.id
        ) AS event_rank
    FROM order_logs l
    WHERE LOWER(l.description) LIKE '%city change processed%'
),
first_city_change AS (
    SELECT * FROM city_change_events WHERE event_rank = 1
),
city_change_orders AS (
    SELECT
        c.order_id,
        c.city_change_reason,
        o.order_status AS final_status,
        ROUND(EXTRACT(EPOCH FROM (o.order_delivery_date - c.log_creation_time)) / 3600.0, 2) AS aging_hours,
        CASE
            WHEN EXTRACT(EPOCH FROM (o.order_delivery_date - o.order_pickup_date)) / 3600.0 >
                 CASE WHEN LOWER(TRIM(o.pickup_city)) = LOWER(TRIM(o.delivery_city)) THEN 24 ELSE 48 END
            THEN TRUE ELSE FALSE
        END AS sla_breached
    FROM first_city_change c
    JOIN orders o ON o.order_id = c.order_id
)
SELECT * FROM city_change_orders ORDER BY order_id;

-- Supporting returned count
WITH city_change_orders AS (
    SELECT DISTINCT l.order_id
    FROM order_logs l
    WHERE LOWER(l.description) LIKE '%city change processed%'
)
SELECT COUNT(*) AS city_change_returned_count
FROM city_change_orders c
JOIN orders o ON o.order_id = c.order_id
WHERE o.order_status = 'Return';


