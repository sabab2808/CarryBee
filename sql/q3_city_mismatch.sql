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
