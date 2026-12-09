# SQL Assessment Documentation

## Scope and assumptions

- All 700 orders are closed historical consignments, so `order_status` is treated as the final outcome.
- Delivery success rate = delivered orders / all orders.
- Return ratio = return orders / all orders for the relevant period or group.
- Daily average return ratio is the arithmetic mean of calendar-day return ratios based on `order_delivery_date`.
- SLA is strict: elapsed pickup-to-delivery time >24 hours for same-city orders or >48 hours for outside-city orders.
- Last seven days means the seven inclusive calendar dates ending on the maximum `order_delivery_date` (2026-04-15 through 2026-04-21).
- Registered city is the third and final comma-separated address component.
- Top delivery men are ranked by delivered order count within delivery city, with `delivery_man_id` as the deterministic tie-breaker.
- Tenure is `(maximum order_delivery_date::date - joining_date::date)` and is evaluated as greater than 30, not greater than or equal.
- City Change is identified by `City Change processed` in the log description. Duplicate events are de-duplicated by the earliest event per order.
- Aging hours = final `order_delivery_date - City Change log_creation_time`.

## Q1

Calculates one overall delivery success percentage, the arithmetic mean of daily return ratios, and the strict SLA breach count.

## Q2

Filters orders to the last seven calendar dates, groups by customer, and returns customers with more than one order.

## Q3

Parses the third address component and compares it case-insensitively with `delivery_city`, returning distinct mismatched customer IDs.

## Q4

Counts final `Delivery` statuses by delivery city and delivery man, ranks with `ROW_NUMBER`, and retains ranks 1 through 3.

## Q5

Joins delivery men to orders, calculates tenure relative to the dataset maximum delivery date, and applies both tenure and return-ratio thresholds.

## Q6

Uses the earliest City Change log per order, extracts the reason after `Reason:`, returns final status and aging/SLA fields, and separately counts returned City Change orders.
