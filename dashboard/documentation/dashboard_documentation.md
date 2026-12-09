# CarryBee Operations Dashboard

The dashboard is a local, interactive HTML view of the supplied assessment data. It is designed for exploration and demonstration, not as a live operational monitoring system. The footer credits **The Enchanters**.

## Open the dashboard

Open [`../CarryBee_Dashboard.html`](../CarryBee_Dashboard.html) in a modern browser. The default order and courier snapshot is bundled locally. Chart.js is loaded from a CDN, so an internet connection is required for charts to render. For a hosted, public-facing version, publish the dashboard and its relative asset folders together; this repository does not contain a public URL.

## Data model and source

| Role          | Dataset      | Snapshot size |
| ------------- | ------------ | ------------: |
| Fact          | Orders       |      700 rows |
| Dimension     | Customers    |      180 rows |
| Dimension     | Delivery men |       48 rows |
| Event history | Order logs   |    4,052 rows |

The dashboard snapshot uses the supplied data. The relevant relationships are `orders.customer_id → customers.id`, `orders.delivery_man_id → delivery_men.id`, and `order_logs.order_id → orders.order_id`. Pickup city and delivery city are separate dimensions.

## Metrics

| Metric                | Definition                                                                                       |
| --------------------- | ------------------------------------------------------------------------------------------------ |
| Total orders          | Count of orders in the current filtered dataset                                                  |
| Delivery success rate | Delivered orders divided by all orders in the current filtered dataset                           |
| Return rate           | Returned orders divided by all orders in the current filtered dataset                            |
| SLA breach count      | Orders taking strictly more than 24 hours on same-city routes or 48 hours on outside-city routes |
| Delivery personnel    | Distinct delivery-man IDs represented in the current filtered data                               |

The unfiltered snapshot contains 700 orders: 473 delivered, 188 returned, and 39 lost. It reports 282 SLA breaches and 48 delivery personnel. These values are reference totals; applying filters changes the displayed subset.

|  Orders |   Success |    Return | SLA breach | Couriers |
| ------: | --------: | --------: | ---------: | -------: |
| **700** | **67.6%** | **26.9%** |    **282** |   **48** |

<p align="center">
  <img src="../../analysis/figures/figure_01_final_outcomes.png" alt="Order outcome breakdown used as the dashboard's starting snapshot" width="720">
</p>

<p align="center"><em>Outcome breakdown for the default dashboard dataset.</em></p>

## Filters and interactions

- Filter by pickup city, delivery city, and delivery date; the KPI cards and charts update from the loaded orders.
- Hover over chart marks to inspect their tooltips.
- Click a status segment, city mark, daily point, or delivery-man bar to open a paginated order-level detail view for that portion.
- Detail views summarize delivered, returned, lost, and SLA-breached orders while preserving the active filters.
- Upload `dashboard/data/orders.csv` and `dashboard/data/delivery_man_performance.csv`, or compatible replacement CSV files, to explore updated records without editing the page source.
- The layout adapts across desktop, tablet, and phone widths and respects the device's reduced-motion preference.

## File layout

| File                                           | Responsibility                                                        |
| ---------------------------------------------- | --------------------------------------------------------------------- |
| `dashboard/CarryBee_Dashboard.html`            | Page structure and asset references                                   |
| `dashboard/assets/css/dashboard.css`           | Layout, responsive styles, and visual presentation                    |
| `dashboard/assets/js/dashboard.js`             | Filtering, chart rendering, tooltips, upload, and drill-down behavior |
| `dashboard/data/dashboard_data.js`             | Bundled default order and courier snapshot                            |
| `dashboard/measures/CarryBee_Measures.dax`     | Reference DAX measures for a Power BI implementation                  |
| `dashboard/screenshots/CarryBee_Dashboard.png` | Dashboard screenshot included with the project                        |

Keep these relative paths intact when moving or hosting the dashboard. The HTML page and local data can be opened directly; charts depend on the Chart.js CDN connection.

## Limitations

- Data is a fixed assessment snapshot unless replacement CSVs are uploaded; there is no live database or API connection.
- Chart rendering depends on the external Chart.js CDN.
- This HTML deliverable is not a native Power BI report and is not publicly hosted.
- Results are descriptive of the supplied data and should not be treated as production service-level monitoring.
