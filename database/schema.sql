BEGIN;

DROP TABLE IF EXISTS order_logs CASCADE;
DROP TABLE IF EXISTS orders CASCADE;
DROP TABLE IF EXISTS delivery_men CASCADE;
DROP TABLE IF EXISTS customers CASCADE;

CREATE TABLE customers (
    id INTEGER PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    address VARCHAR(500) NOT NULL
);

CREATE TABLE delivery_men (
    id INTEGER PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    working_area VARCHAR(100) NOT NULL,
    joining_date TIMESTAMP NOT NULL
);

CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    order_status VARCHAR(50) NOT NULL,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    delivery_man_id INTEGER NOT NULL REFERENCES delivery_men(id),
    pickup_city VARCHAR(100) NOT NULL,
    delivery_city VARCHAR(100) NOT NULL,
    order_pickup_date TIMESTAMP NOT NULL,
    order_delivery_date TIMESTAMP NOT NULL
);

CREATE TABLE order_logs (
    id INTEGER PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES orders(order_id),
    current_status VARCHAR(100) NOT NULL,
    description TEXT,
    city VARCHAR(100),
    log_creation_time TIMESTAMP NOT NULL,
    log_update_time TIMESTAMP NOT NULL
);

CREATE INDEX idx_orders_customer ON orders(customer_id);
CREATE INDEX idx_orders_delivery_man ON orders(delivery_man_id);
CREATE INDEX idx_orders_delivery_city ON orders(delivery_city);
CREATE INDEX idx_orders_delivery_date ON orders(order_delivery_date);
CREATE INDEX idx_order_logs_order ON order_logs(order_id);
CREATE INDEX idx_order_logs_status ON order_logs(current_status);
COMMIT;
