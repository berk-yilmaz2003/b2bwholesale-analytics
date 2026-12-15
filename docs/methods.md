# Audit notes and pricing model

[Back to the case](../README.md)

## Which records count?

The workbook contains 1,000 transaction rows and 55 product rows. The analysis uses the original Transactions and Products sheets. Copies and scratch calculations are ignored.

- Removing one exact duplicate left 999 unique transaction IDs. I normalized spacing, case and verified punctuation variants before joining on product ID.
- The product file contained 50 distinct usable IDs. One blank ID repeated a known cable. Two waste bag records disagreed on subcategory, so the rebuild leaves that field unresolved. The join checks that each product key matches at most once.
- Three transactions lacked product IDs. They remain in financial totals when otherwise valid. The pricing models require a known product so all specifications use comparable records.
- One impossible date and one 2026 sale fall outside the two-year comparison. Eight more rows fail price, discount or quantity checks, leaving 989 financial records. Missing discounts remain unknown. The €9,999.99 list price was inconsistent with the same product’s other prices of roughly €14–16.
- The negative quantity remains as a possible return in net sales and gross profit. Removing it would raise 2024 sales by €61.80 and gross profit by €15.60. It is excluded from pricing.
- Three sales worth €233.83 had missing, negative or implausible costs. Gross profit and its revenue denominator both exclude them. This leaves 986 usable margin records. Gross profit for those three sales remains unknown.
- The bulk order was 50 times the next-largest quantity observed for that product. Both scenarios use identical rules for every other row.

### Correction to the initial analysis

An audit found a €19.78 discount against a €4.78 unit list price on eight units. The earlier export counted −€120.00 in sales and −€142.64 in gross profit. The rebuild excludes the row pending verification, applying the same rule to every discount at or above list price. This changes 2024 revenue from €66,755.99 to €66,875.99 and gross profit from €16,781.30 to €16,923.94. Revenue growth changes from 42.23% to 41.98%. The pricing sample already excluded this transaction.

## Metric definitions

List price, discount and cost are treated as per-unit euro amounts. The original pricing CSV displayed pound symbols. The underlying numeric values matched the workbook’s list price less discount for all 985 model observations. No currency conversion was applied.

- Net unit price = list price − discount. Sales = quantity × net unit price.
- Gross profit = quantity × (net unit price − unit cost). Gross margin = total gross profit / total sales with usable costs. The latter is called `matched_sales` in the CSVs.
- Revenue growth = current sales / prior sales − 1. The bulk sale’s contribution to the increase is €25,300 / €28,072.88.
- Annual retention = identified customers with eligible sales in both years / identified 2024 customers. Each account counts once. The retained cohort spent €64,690.99 in 2024 and €87,823.14 in 2025, or €62,523.14 excluding the order.
- Customer shares use €94,920.51 of attributed sales. One €28.36 sale lacked a customer ID. Spend tiers use calendar-year 2025 revenue per account. The €250 threshold approximates the median of €239.84. The €1,000 threshold isolates a smaller group above the €711.60 upper quartile. These are exploratory cutoffs. Membership is recalculated in each scenario.
- Small accounts spent under €250, medium accounts spent €250 to below €1,000, and large accounts spent €1,000 or more. The [segment totals](../results/segments.csv) show both scenarios.

## Pricing diagnostics

Each transaction has equal weight. The dependent variable is net unit selling price in euros. The slope is the estimated unit price difference per extra unit purchased. Product indicators allow different starting prices, and a year indicator allows a common shift in 2025.

| Specification | Rows | Quantity slope | HC3 SE | p-value | R² |
|---|---:|---:|---:|---:|---:|
| Quantity only | 985 | −0.000933 | 0.005802 | 0.872 | 0.00019 |
| Product controls | 985 | −0.000250 | 0.006275 | 0.968 | 0.99512 |
| Product controls, excluding bulk order | 984 | −0.006525 | 0.001273 | <0.001 | 0.99533 |
| Product and year controls, excluding bulk order | 984 | −0.006536 | 0.001274 | <0.001 | 0.99533 |

The large jump in R² reflects price differences between products. The 5,000-unit sale sits far from the other quantities and strongly influences the fitted slope. HC3 standard errors account for unequal residual variance but do not address repeated purchases by the same customer. The [full estimates](../results/pricing.csv) use two-sided t tests with residual degrees of freedom.

A next step would compare quantity bands within products, account for recurring customer terms and cluster uncertainty by customer. The model assumes a common euro slope across different selling units. The realized discount directly enters the price calculation, so adding it as a control would obscure part of the relationship of interest.

## Source workflow

With authorized access to the original workbook, put a copy in the ignored `private/` directory as `source.xlsx`. Install the dependencies from the README. Run these commands from the project root using Python and base R 4.x.

```bash
python analysis/prepare.py private/source.xlsx
Rscript analysis/pricing.R
python analysis/dashboard.py
python analysis/figure.py
```

The preparation script expects the original column order and verifies case-specific counts. It writes a local pricing extract and public summaries. Only the aggregate CSVs belong in version control. The dashboard is designed for this fixed case and includes case-specific commentary. Review that commentary if changing the input data.
