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

## Validation
Total 700, delivered 473, returned 188, lost 39, SLA breaches 282, and 48 delivery personnel.
