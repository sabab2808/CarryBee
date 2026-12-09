# CarryBee Assessment Requirements

## Submission

- Final PDF with editable SQL text, assumptions/comments, dashboard screenshots, and public dashboard link.
- Submission form collects name, email, mobile number, CV, and submission files.
- Label each task clearly and keep formatting professional.

## Source Datasets

- orders.xlsx: closed historical consignments; `order_status` is final outcome.
- order_logs.xlsx
- delivery_men.xlsx
- customers.xlsx

## SQL Task

Q1: overall delivery success rate; daily average return ratio; SLA breach count using 24 hours for same-city and 48 hours outside-city.
Q2: count customers with more than one order in the last 7 days; optional supporting customer list.
Q3: distinct customers whose delivered city differs from registered address city (`area, zone, city`).
Q4: top 3 delivery men by delivered order count within each delivery city.
Q5: delivery men with tenure >30 days and return ratio >20%; fields include ID, name, working area, tenure, total orders, returned orders, and ratio.
Tenure is relative to the maximum `order_delivery_date`.
Q6: all order IDs with City Change in logs, final status, aging hours, SLA breach; report count ultimately returned.

## Dashboard

- Power BI or publicly viewable Looker Studio.
- Use only supplied datasets.
- Use pickup_city and delivery_city as city dimensions.
- Minimums: total orders, delivery success rate, SLA breach count/rate, status mix, delivery-city performance, and delivery-man performance.
- Public link must be included in the PDF.

## PDF Structure

- Clean and professional; SQL as editable text rather than screenshots.
- Include all SQL queries, assumptions/comments, every dashboard page screenshot, and public link.
