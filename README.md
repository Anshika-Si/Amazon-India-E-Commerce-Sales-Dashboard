# Amazon India fashion sales

The sales sheet covers 31 March to 29 June 2022. One order can contain several items, so the report counts both order lines and distinct orders. Removing six exact duplicates from 128,949 rows leaves 128,943 lines across 120,352 orders.

## Open the report

Download and extract the whole repository. Open [Amazon_Sales_Dashboard.pbip](PowerBI/Amazon_Sales_Dashboard.pbip) in Power BI Desktop and select **Home → Refresh**. Keep both folders beside the project file.

Select **Merchant** under Fulfilment. The line cancellation rate is 17.47%, compared with 12.80% for Amazon fulfilment. Product mix and delivery location could explain part of that gap. Clear the filter to see the totals below.

| Metric | All channels |
|---|---:|
| Adjusted revenue | ₹71,772,313.62 |
| Adjusted value per distinct order, including cancellations | ₹596.35 |
| Cancelled lines | 18,338 of 128,943 (14.22%) |
| Set and Kurta share of recorded quantity | 90,334 of 116,648 (77.44%) |
| Maharashtra and Karnataka share of adjusted revenue | ₹21,881,505 (30.49%) |

The totals include 124 lines marked Non-Amazon. Select Amazon.in under Sales channel to exclude them.

## How the numbers were calculated

Cancelled lines contribute zero revenue. The notebook uses the median after that adjustment (₹545) for 231 missing amounts. Using only positive amounts gives a median of ₹625 and raises the total by ₹18,480. Pending and returned items remain in the estimate, so it cannot establish final receipts. Recorded quantity includes cancelled lines.

[analysis.ipynb](analysis.ipynb) checks the figures using Sales.csv. [reproduce.py](reproduce.py) reads the 23-column workbook and groups the 13 statuses. To regenerate the reduced CSV, install the packages in requirements.txt and run `python reproduce.py path/to/sales_dataset.xlsx`. The report has its own embedded copy of the reduced data.

## Source

Based on [Tharun Kumar Srinivasan’s sales project](https://github.com/Tharun-Design/ecommerce-sales-dashboard) and its [sales workbook](https://github.com/Tharun-Design/ecommerce-sales-dashboard/blob/main/sales_dataset.xlsx). This AI-assisted reproduction checks the order counts and revenue assumptions and rebuilds the Power BI report.
