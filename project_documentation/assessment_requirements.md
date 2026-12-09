# CarryBee Assessment Requirements

This document records the requested deliverables from the supplied technical assessment and the status of this repository. Requirements are distinguished from completed work so that unavailable publishing steps are not mistaken for delivered artifacts.

## Submission package

The assessment requests a professional PDF containing clearly labeled tasks, editable SQL text, assumptions and comments, screenshots for every dashboard page, and a public dashboard link. It also requests submission-form details and supporting files.

**Repository status:** A final assessment PDF and local dashboard screenshot are prepared. A hosted public dashboard URL and native Power BI report are not available; the remaining items are recorded in the [acceptance checklist](acceptance_checklist.md).

## Supplied datasets

The analysis uses the provided workbooks:

- `orders.xlsx` — closed historical consignments; `order_status` is treated as the final outcome.
- `order_logs.xlsx` — order event history.
- `delivery_men.xlsx` — courier attributes and joining dates.
- `customers.xlsx` — customer attributes and registered address.

The canonical copies used by scripts are in `source_data/`. See the [dataset profile](dataset_analysis.md) for counts and parsing rules.

## SQL tasks

| Task | Requirement                                                                                                                                               |
| ---- | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Q1   | Overall delivery success rate, daily average return ratio, and SLA breach count using 24 hours for same-city orders and 48 hours for outside-city orders. |
| Q2   | Count customers with more than one order in the last seven days; optionally provide the supporting customer list.                                         |
| Q3   | Find distinct customers whose delivery city differs from the city in their registered `area, zone, city` address.                                         |
| Q4   | Rank the top three delivery men by delivered-order count within each delivery city.                                                                       |
| Q5   | Find delivery men with tenure greater than 30 days and return ratio greater than 20%, including the requested identifying and order-count fields.         |
| Q6   | List orders with a City Change event, final status, aging hours, and SLA breach flag; report the count ultimately returned.                               |

The exact boundaries, date window, tie-breaker, and event-deduplication rules are described in [SQL assessment documentation](../sql/SQL_DOCUMENTATION.md).

## Dashboard requirements

The assessment requests a Power BI or publicly viewable Looker Studio dashboard, using only the supplied datasets. It identifies `pickup_city` and `delivery_city` as city dimensions and requires at least total orders, delivery success, SLA breach count/rate, status mix, delivery-city performance, and delivery-man performance. The public link is expected in the PDF.

**Repository status:** A local interactive HTML dashboard covers the listed operational metrics and supports city/date filters and chart drill-down. It is not a hosted dashboard and does not satisfy the public-link requirement until published. See the [dashboard guide](../dashboard/documentation/dashboard_documentation.md).

## PDF structure

The requested PDF should be clean and professional, show SQL as editable text rather than screenshots, include assumptions and comments, include each dashboard page screenshot, and provide the public dashboard link. The current PDF includes the available assessment content; the missing hosted link and native Power BI report remain explicit follow-up items.
