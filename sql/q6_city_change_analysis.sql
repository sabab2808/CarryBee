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
