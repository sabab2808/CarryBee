# SQL Assessment Guide

This folder contains the six SQL queries prepared for the CarryBee technical assessment and a combined assessment script. PostgreSQL is the target dialect. Local checks used SQLite where a PostgreSQL server was unavailable; that local validation should not be presented as PostgreSQL execution evidence.

## Query index

| Query | File                                                           | Purpose                                                      |
| ----- | -------------------------------------------------------------- | ------------------------------------------------------------ |
| Q1    | [`q1_delivery_success_sla.sql`](q1_delivery_success_sla.sql)   | Delivery success, daily return ratio, and SLA breaches       |
| Q2    | [`q2_repeat_customers.sql`](q2_repeat_customers.sql)           | Customers with multiple orders in the final seven-day window |
| Q3    | [`q3_city_mismatch.sql`](q3_city_mismatch.sql)                 | Delivery city versus registered address city                 |
| Q4    | [`q4_top_delivery_men.sql`](q4_top_delivery_men.sql)           | Top three couriers by delivered orders within delivery city  |
| Q5    | [`q5_delivery_man_analysis.sql`](q5_delivery_man_analysis.sql) | Courier tenure and return-ratio thresholds                   |
| Q6    | [`q6_city_change_analysis.sql`](q6_city_change_analysis.sql)   | City Change orders, aging, final status, and SLA             |
| All   | [`complete_assessment.sql`](complete_assessment.sql)           | Combined assessment query set                                |

Supporting schema and database validation files are in [`../database/`](../database/). Result exports and independent comparison files are in [`../sql_results/`](../sql_results/).

## Shared definitions and assumptions

- The 700 orders are closed historical consignments; `order_status` is treated as the final outcome.
- Delivery success rate is delivered orders divided by all orders in the relevant population.
- Return ratio is returned orders divided by all orders in the relevant population.
- Daily average return ratio is the arithmetic mean of calendar-day return ratios, grouped by `order_delivery_date`.
- Same-city SLA is 24 hours and outside-city SLA is 48 hours. A breach is strictly greater than the threshold.
- The final seven-day window is the seven inclusive calendar dates ending on the maximum `order_delivery_date`: **15–21 April 2026**.
- Registered city is parsed from the final comma-separated address component. Comparison is trimmed and case-insensitive.
- Top couriers are ranked within delivery city by delivered-order count; `delivery_man_id` resolves ties deterministically.
- Courier tenure is the maximum dataset `order_delivery_date` date minus `joining_date` date. The condition is strictly greater than 30 days.
- City Change events are identified by `City Change processed`. Multiple matching events for one order are reduced to the earliest event.
- City Change aging is the final order delivery timestamp minus the retained event timestamp.

## Task notes

### Q1 — Delivery and service levels

Returns the overall success measure, the mean of daily return ratios, and the count of orders that exceed the applicable city-based SLA.

### Q2 — Repeat customers

Filters to the final seven inclusive calendar dates, groups orders by customer, and counts customers with more than one order in that window.

### Q3 — City mismatch

Extracts the registered city from the address and compares it with the delivery city, returning distinct mismatched customer IDs.

### Q4 — Top couriers by city

Counts final `Delivery` statuses for each delivery-city/courier pair, ranks the counts within city, and retains ranks one through three.

### Q5 — Courier tenure and return ratio

Calculates tenure relative to the dataset's maximum delivery date and applies both strict thresholds: more than 30 days of tenure and more than 20% return ratio.

### Q6 — City Change orders

Uses the earliest matching event for each order, extracts the reason after `Reason:`, returns the final outcome and aging/SLA fields, and reports the count of City Change orders ultimately returned.

## Execution notes

The SQL files expect the relational tables and column names defined in [`../database/schema.sql`](../database/schema.sql). The import script requires a configured `CARRYBEE_DATABASE_URL` and Python database dependencies. Check the target database and connection settings before running imports; the current import script appends rows, so do not rerun it against populated tables without first planning for duplicates or clearing the target tables.
