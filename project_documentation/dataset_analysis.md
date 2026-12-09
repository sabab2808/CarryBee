# Dataset Analysis

> **Profile summary**<br>
> Four supplied datasets · 4,980 records · no missing cells or exact duplicate rows

## Dataset profile

| Dataset      | Records | Columns | Duplicate rows | Missing cells |
| ------------ | ------: | ------: | -------------: | ------------: |
| Orders       |     700 |      14 |              0 |             0 |
| Order logs   |   4,052 |       7 |              0 |             0 |
| Delivery men |      48 |       4 |              0 |             0 |
| Customers    |     180 |       4 |              0 |             0 |

## Key findings

- Order dates span **1 March 2026, 09:20:46** to **21 April 2026, 05:16:38**.
- Log dates span **1 March 2026, 07:19:25** to **21 April 2026, 05:21:38**.
- Final outcomes: **473 delivered**, **188 returned**, and **39 lost**.
- Order IDs are unique, and all customer, delivery-man, and log foreign keys resolve.
- Twelve cities appear consistently across the city fields.

## Parsing and event rules

- Registered city is parsed from the final comma-separated address component.
- City Change events are identified from the log description. Duplicate events are reduced to the earliest event for each order.
