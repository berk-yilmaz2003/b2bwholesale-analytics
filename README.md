# How much of a wholesaler’s growth could repeat?

**Berk Yılmaz** · Commercial analytics · Synthetic B2B office supplies data · 2024–2025

Revenue rose **41.98%** in 2025, while gross profit grew **3.66%**. One customer bought 5,000 rolls of thermal labels in March. That order accounted for **90.1% of the revenue increase** and earned just €0.10 per roll before operating expenses.

I would keep the sale in the results and ask the account manager to verify the invoice, unit of measure and likelihood of a repeat purchase before using it in next year’s forecast.

![Monthly revenue and gross margin. The March 2025 order added €25,300 and brought the monthly margin down from 23.1% to 5.2%.](figures/performance.png)

**Explore the numbers** · Download [dashboard.html](dashboard.html) and open it locally in a browser. Switch between all valid sales and the scenario excluding the March order. The dashboard works offline.

## What changes without the order?

| Metric | 2024 | 2025 | 2025 excluding the order |
|---|---:|---:|---:|
| Revenue | €66,875.99 | €94,948.87 | €69,648.87 |
| Gross profit | €16,923.94 | €17,543.53 | €17,043.53 |
| Gross margin | 25.40% | 18.48% | 24.47% |
| Year-on-year revenue growth | — | 41.98% | 4.15% |
| Year-on-year gross profit growth | — | 3.66% | 0.71% |

The order earned €500 in gross profit on €25,300 of sales, a **1.98% margin**. Its removal brings the annual margin close to the prior year’s level. Excluding the order tests dependence on one sale. It does not establish that the transaction was an error.

## Three decisions for the commercial team

**1. Check what returning accounts actually spent.** Of 123 customers in 2024, 111 bought again in 2025. Spending by those same accounts grew 35.76% with the bulk order and fell 3.35% without it. Review which returning accounts cut spending and whether they placed fewer orders or bought a different mix of products.

**2. Prioritize accounts by repeat business and gross profit.** Nineteen of 126 customers generated 68.19% of identified 2025 revenue. Without the order, the buyer drops to the medium tier and the remaining 18 large accounts still generate 55.39%. Review those accounts for renewal risk and profitability before assigning extra sales support.

**3. Review bulk quotes before changing list prices.** The two largest gel pen sales earned €86 on €1,918 of revenue, a 4.48% margin. The other nine earned €102.02 on €627.41, a 16.26% margin. Check contract terms, product costs and fulfillment expenses on large quotes. A blanket price increase would require evidence about how buyers respond.

## Do buyers pay less per unit on larger orders?

Quantity alone explained just 0.019% of the variation in unit prices. Comparing purchases of the same product and excluding the exceptional order revealed a negative association. With a year control, a 10-unit difference in quantity corresponded to about **€0.065 less per unit**. The result is sensitive to one observation and cannot establish that larger orders cause lower prices.

[Model results and cleaning decisions](docs/methods.md) · [Regression code in R](analysis/pricing.R) · [Aggregate data](results/)

## Reproduce the analysis

I used Excel and Power Query to inspect and prepare the original data, Power BI for commercial analysis and R for pricing. This portfolio edition adds a Python rebuild, an independent check of the pricing results and an offline dashboard. The source workbook, embedded Power BI data and interview materials are omitted. The public summaries contain no customer names or account IDs.

From the repository root, rebuild the dashboard and check that monthly sales, margins and customer totals reconcile using Python 3.11+.

```bash
python analysis/dashboard.py
```

To regenerate the figure, install the Python dependencies and run the plotting script.

```bash
python -m pip install -r requirements.txt
python analysis/figure.py
```

The [source workflow](docs/methods.md#source-workflow) documents the additional steps for someone with access to the original workbook.
