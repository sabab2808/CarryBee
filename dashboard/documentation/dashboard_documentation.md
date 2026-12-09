# CarryBee Dashboard Documentation

## Delivery status

Power BI Desktop 2.160 is installed, but the native `.pbix` and public Publish-to-web URL could not be created by this automation pass. No PBIX or public URL is claimed. A verified browser dashboard fallback was created using only the provided datasets and saved as `dashboard/CarryBee_Dashboard.html`.

## Data model

- Fact: `orders` (700 rows)
- Dimensions: `customers`, `delivery_men`, `order_logs`
- Relationships: orders.customer_id -> customers.id; orders.delivery_man_id -> delivery_men.id; order_logs.order_id -> orders.order_id
- City dimensions: pickup_city and delivery_city

## KPI definitions

- Total Orders = count of order_id
- Delivery Success Rate = count with order_status = Delivery / count of order_id
- Return Rate = count with order_status = Return / count of order_id
- SLA Breach Count = orders with elapsed pickup-to-delivery time strictly greater than 24 hours for same-city or 48 hours for outside-city
- Delivery Personnel = distinct delivery_man_id

## Visuals

1. Order status distribution
2. Orders and delivery success by delivery city
3. Daily return ratio
4. Top delivery men by delivered order count

## Interactions and layout

- Delivery-city, pickup-city, and delivery-date filters recalculate all five KPI cards and all four charts from the currently loaded order data.
- Clicking a chart segment opens matching orders and compares city, date, or delivery-man success, return, and SLA breach rates with the filtered network baseline. Status selections show the network-wide outcome mix.
- Clicking a status slice, city bar or point, daily point, or delivery-man bar opens a paginated order-level drill-down with delivery, return, loss, and SLA figures; active filters remain applied.
- The page adapts its filter, KPI, and chart grids for desktop, tablet, and phone widths; motion is reduced when the device requests reduced motion.
- Dashboard footer identifies the team as **The Enchanters**.
- Presentation and behavior are separated into `dashboard/assets/css/dashboard.css` and `dashboard/assets/js/dashboard.js`; the initial order and courier snapshot is in `dashboard/data/dashboard_data.js`. Relative script and stylesheet links keep the dashboard working when opened as a local HTML file.
- You can load `dashboard/data/orders.csv` and `dashboard/data/delivery_man_performance.csv`, or matching updated CSV files, in the page. Filters, KPI cards, status categories, city lists, and charts recalculate from the loaded records without editing the HTML. Chart.js is loaded from its CDN.

## Validation

Total 700, delivered 473, returned 188, lost 39, SLA breaches 282, and 48 delivery personnel.

These totals are the unfiltered snapshot values. Interactive filters show the corresponding subset.
