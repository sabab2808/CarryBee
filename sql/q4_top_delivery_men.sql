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
