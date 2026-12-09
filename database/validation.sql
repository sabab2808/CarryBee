SELECT 'customers' AS table_name, COUNT(*) AS row_count FROM customers
UNION ALL SELECT 'delivery_men', COUNT(*) FROM delivery_men
UNION ALL SELECT 'orders', COUNT(*) FROM orders
UNION ALL SELECT 'order_logs', COUNT(*) FROM order_logs;

SELECT order_status, COUNT(*) AS order_count
FROM orders GROUP BY order_status ORDER BY order_count DESC;

SELECT
    (SELECT COUNT(*) FROM orders o LEFT JOIN customers c ON c.id=o.customer_id WHERE c.id IS NULL) AS missing_customers,
    (SELECT COUNT(*) FROM orders o LEFT JOIN delivery_men d ON d.id=o.delivery_man_id WHERE d.id IS NULL) AS missing_delivery_men,
    (SELECT COUNT(*) FROM order_logs l LEFT JOIN orders o ON o.order_id=l.order_id WHERE o.order_id IS NULL) AS missing_orders;
