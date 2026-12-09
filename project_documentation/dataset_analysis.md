# Dataset Analysis

- Orders: 700 rows, 14 columns; no exact duplicates or missing values.
- Order logs: 4052 rows, 7 columns; no exact duplicates or missing values.
- Delivery men: 48 rows, 4 columns; no exact duplicates or missing values.
- Customers: 180 rows, 4 columns; no exact duplicates or missing values.
- Order date range: 2026-03-01 09:20:46 to 2026-04-21 05:16:38.
- Log date range: 2026-03-01 07:19:25 to 2026-04-21 05:21:38.
- Final status: Delivery=473, Return=188, Lost=39.
- Order IDs are unique; all customer, delivery-man, and log foreign keys resolve.
- Twelve cities appear consistently across city fields.
- Address city is parsed from the final comma-separated component.
- City Change events are detected from the log description; duplicates are de-duplicated by earliest event per order.
