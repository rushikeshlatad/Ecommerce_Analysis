# E-commerce Sales & Customer Behaviour Analysis

An end-to-end exploratory data analysis project using the **UCI Online Retail II** dataset. The project combines transaction-level data preparation with sales and revenue analysis, product performance exploration, and RFM-based customer segmentation.

> **Project status:** Sales/revenue analysis, product performance analysis, and RFM segmentation are documented in the analysis notebook. Cohort analysis and customer retention are planned next steps and are not yet represented as completed results in the current notebook.

## 1. Problem Statement

An online retail business generates a large volume of transaction records across products, customers, countries, and time. Raw transaction data alone does not clearly show which products and markets drive revenue, how sales change over time, or which customers contribute the most value.

The goal of this project is to transform the raw retail transaction data into actionable business insights by answering questions such as:

- How much revenue and how many orders does the business generate?
- How does revenue change month over month?
- Which countries contribute the most to sales?
- Which products generate the highest revenue and sell the most units?
- Which products have comparatively high return activity?
- Which customers are the most recent, frequent, and valuable purchasers?
- How are customers distributed across actionable RFM segments?

## 2. Data Source

**Dataset:** Online Retail II  
**Publisher:** UCI Machine Learning Repository  
**Source:** [UCI – Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii)

The dataset contains transactions from a UK-based online retailer. The original workbook contains two worksheets:

- `Year 2009-2010`
- `Year 2010-2011`

The transaction fields used in this project are:

| Column | Description |
|---|---|
| `Invoice` | Invoice number; invoices prefixed with `C` indicate cancellations |
| `StockCode` | Product/item identifier |
| `Description` | Product description |
| `Quantity` | Number of units; negative values can represent returns/cancellations |
| `InvoiceDate` | Date and time of the transaction |
| `Price` | Unit price |
| `Customer ID` | Customer identifier; some records are missing it |
| `Country` | Customer's country |

## 3. Data Ingestion

The workbook is read sheet by sheet using Pandas and `openpyxl`. Both sheets have the same eight columns.

```python
import pandas as pd
from pathlib import Path

BASE_DIR = Path.cwd()
EXCEL_FILE = BASE_DIR / "data" / "online_retail_II.xlsx"

df_2009 = pd.read_excel(
    EXCEL_FILE,
    sheet_name="Year 2009-2010",
    engine="openpyxl"
)

df_2010 = pd.read_excel(
    EXCEL_FILE,
    sheet_name="Year 2010-2011",
    engine="openpyxl"
)

df = pd.concat([df_2009, df_2010], ignore_index=True)
```

The combined dataset used as the starting point for the cleaning workflow contains **1,067,371 rows** (525,461 from the first sheet and 541,910 from the second), with eight columns.

After the cleaning workflow, the analysis notebook loads `data/cleaned_data.csv`, containing **1,033,036 rows and 8 columns**. The notebook parses `InvoiceDate` as a datetime column when reading the CSV.

```python
df = pd.read_csv(
    Path("data") / "cleaned_data.csv",
    parse_dates=["InvoiceDate"]
)
```

## 4. Data Understanding & Cleaning

### 4.1 Dataset structure and date coverage

| Worksheet | Rows | Columns | Date coverage |
|---|---:|---:|---|
| Year 2009-2010 | 525,461 | 8 | 2009-12-01 to 2010-12-09 |
| Year 2010-2011 | 541,910 | 8 | The second worksheet begins in December 2010 and continues into 2011 |
| Combined before cleaning | 1,067,371 | 8 | Both worksheets have overlapping date coverage |

The date ranges overlap in **December 2010 (1–9 December)**. This overlap was considered during inspection. Equal row counts in an overlapping date range should not be treated as proof that the rows are identical; exact record-level comparison is required before removing any rows.

### 4.2 Missing values

The initial missing-value counts from the two worksheets were:

| Column | Year 2009-2010 | Year 2010-2011 |
|---|---:|---:|
| Invoice | 0 | 0 |
| StockCode | 0 | 0 |
| Description | 2,928 | 1,454 |
| Quantity | 0 | 0 |
| InvoiceDate | 0 | 0 |
| Price | 0 | 0 |
| Customer ID | 107,927 | 135,080 |
| Country | 0 | 0 |

In the cleaned dataset loaded by the analysis notebook:

| Column | Missing values |
|---|---:|
| Description | 363 |
| Customer ID | 235,151 |
| All other columns | 0 |

**Missing-value handling decisions:**

- Missing `Description` values were filled where a reliable description could be identified from another row with the same `StockCode`. This reduced missing descriptions from **4,275 to 363** (a **91.51% reduction**).
- The remaining 363 descriptions were not arbitrarily filled.
- Rows with missing `Customer ID` were retained in the overall dataset. They can still contribute to sales and country-level analysis, but they cannot be assigned to an individual customer for RFM analysis.
- Rows were not globally dropped simply because one or more fields were null.

### 4.3 Duplicates

Exact duplicate rows identified during initial inspection:

| Worksheet | Duplicate rows |
|---|---:|
| Year 2009-2010 | 6,865 |
| Year 2010-2011 | 5,268 |

Duplicate records were inspected as part of data quality assessment. Duplicate-looking transaction lines should be removed only after checking whether they are accidental duplicates or legitimate repeated line items.

### 4.4 Unique values and transaction checks

The first worksheet contained:

- **40 unique countries**
- **28,816 unique invoice values**
- **4,632 unique stock codes**
- **4,383 unique non-null customer IDs**
- **12,326 negative-quantity records**
- **3,687 zero-price records**
- **3 negative-price records**
- **10,206 invoice rows with an invoice value beginning with `C`**

The combined cleaned dataset contains **1,033,036 rows**, **363 missing descriptions**, and **235,151 missing Customer IDs**.

### 4.5 Data preparation rules used in analysis

- Revenue is calculated as `Quantity × Price`.
- Invoices beginning with `C` are treated as cancellation invoices for the relevant analyses.
- Positive quantities and positive prices are used to define completed sales in the main sales and product performance calculations.
- Returns/cancellations are retained in the source dataset and considered separately.
- Customer-centric analysis excludes missing customer identifiers, while overall sales analysis does not.

## 5. Key Analysis & Observations

### 5.1 Sales and Revenue Analysis

For the main sales KPI calculations, the notebook filters out cancellation invoices and records with non-positive quantity or price. This produces a sales dataset of **1,007,913 rows**.

| KPI | Result |
|---|---:|
| Gross sales revenue | 20,476,260.45 |
| Unique invoices/orders | 40,077 |
| Units sold | 11,205,148 |
| Identified customers | 5,878 |
| Average order value | 510.92 |

*Revenue is expressed in the dataset's price currency; the source notebook does not apply a currency conversion.*

#### Monthly revenue trend

![Monthly gross sales revenue](ecommerce_readme_figures/monthly_revenue.png)

**Observations:**

- Revenue increased notably in September–November 2010.
- November 2010 generated approximately **1.46 million** in revenue.
- The highest monthly revenue in the observed period was approximately **1.50 million in November 2011**.
- December 2011 is a partial month in the dataset, so its lower total should not be compared directly with full months.

#### Country-wise revenue

![Top countries by gross sales revenue](ecommerce_readme_figures/country_revenue.png)

**Observations:**

- The United Kingdom is the dominant market, generating approximately **17.41 million**, or **85.03%** of total sales revenue.
- EIRE and the Netherlands are the next largest contributors, at approximately **658.8K** and **554.0K**, respectively.
- Germany and France are also among the top revenue-generating countries.

#### Returns and cancellations

The notebook separately identifies negative-quantity records and invoices beginning with `C`. It records **22,496 negative-quantity rows** and **19,104 rows whose invoice value begins with `C`** in the cleaned dataset. These are row counts, not necessarily counts of unique return or cancellation events.

Return and cancellation percentages are calculated separately at country and month levels. Their interpretation depends on the selected denominator: returned value relative to gross sales, and cancelled unique invoices relative to all unique invoices.

### 5.2 Product Performance Analysis

The product analysis is designed to examine:

- Products ranked by sales revenue.
- Products ranked by units sold.
- Products with the lowest revenue among products with sales.
- Product-level returned quantities and returned value.
- Each product's contribution to total revenue.
- Monthly revenue trends for the five highest-revenue products.

The analysis uses `StockCode` as the product identifier and maps a representative non-null description to each stock code for readable reporting. Product return metrics should be interpreted alongside sales volume to avoid overemphasizing products with very few sales.

### 5.3 RFM Customer Segmentation

RFM is calculated only for valid sales records with a known `Customer ID`. The current RFM dataset contains **779,425 transaction rows** and **5,878 unique customers**.

- **Recency:** Days since the customer's latest purchase, measured relative to one day after the maximum transaction date in the RFM dataset.
- **Frequency:** Number of unique invoices per customer.
- **Monetary:** Sum of positive sales revenue per customer.

Each metric is scored into five quintile groups. Recency is scored in reverse order (lower recency receives a higher score), while Frequency and Monetary are scored so that higher values receive higher scores. Rule-based segments are then assigned.

#### RFM segment results

| Segment | Customers | Customer share | Revenue contribution |
|---|---:|---:|---:|
| Champions | 1,289 | 21.93% | 68.03% |
| Loyal Customers | 657 | 11.18% | 10.78% |
| Cannot Lose Them | 223 | 3.79% | 5.65% |
| Potential Loyalists | 711 | 12.10% | 4.69% |
| Hibernating | 1,526 | 25.96% | 3.77% |
| At Risk | 602 | 10.24% | 3.50% |
| Need Attention | 703 | 11.96% | 3.26% |
| New Customers | 167 | 2.84% | 0.32% |

![RFM revenue contribution](ecommerce_readme_figures/rfm_revenue_contribution.png)

**Key observations:**

- Champions account for **21.93% of customers** but contribute **68.03% of RFM customer revenue**.
- Hibernating customers form the largest segment by count (**25.96%**) but contribute **3.77% of RFM revenue**.
- Loyal Customers contribute **10.78%** of RFM revenue.
- The 223 customers in the Cannot Lose Them segment contribute **5.65%** of RFM revenue and have high historical frequency and monetary value but high recency.

These findings suggest that retaining Champions and re-engaging high-value inactive customers may be important business priorities. Segment labels are based on the project's explicit RFM scoring rules and are relative to this dataset.

## 6. Visualizations

The notebooks use **Matplotlib, Seaborn, and Plotly** for visual exploration, including:

- Monthly revenue trend.
- Country-wise revenue comparison.
- Product revenue and quantity rankings.
- Product return analysis.
- RFM customer distribution by segment.
- RFM segment revenue contribution.
- Frequency vs. Monetary scatter plot.
- Recency vs. Frequency scatter plot.
- Recency, Frequency, and Monetary distributions.

## 7. Tech Stack

- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn
- Plotly
- Jupyter Notebook
- openpyxl

## 8. Repository Structure

```text
Ecommerce_Analysis/
│
├── data/
│   ├── online_retail_II.xlsx       # Download separately from UCI
│   ├── cleaned_data.csv            # Generated by the cleaning notebook
│   ├── rfm_customer_segments.csv   # Generated RFM customer-level output
│   └── rfm_segment_summary.csv     # Generated RFM segment summary
│
├── data_inspection_AND_cleaning.ipynb
├── data_analysis.ipynb
├── ecommerce_readme_figures/
└── README.md
```

The raw workbook and generated CSV files may be excluded from Git if they make the repository too large. Follow the UCI dataset's terms and link to the original source.

## 9. How to Run

1. Clone the repository.
2. Download the Online Retail II workbook from the [UCI dataset page](https://archive.ics.uci.edu/dataset/502/online+retail+ii).
3. Place the workbook at `data/online_retail_II.xlsx`.
4. Install the required packages:

```bash
pip install pandas numpy matplotlib seaborn plotly openpyxl jupyter
```

5. Run `data_inspection_AND_cleaning.ipynb` to inspect, prepare, and export the cleaned dataset.
6. Run `data_analysis.ipynb` to perform the sales, product, and RFM analyses.

## 10. Next Steps

- Complete cohort analysis and customer retention analysis.
- Validate return and cancellation logic at invoice and line-item level.
- Add more product-level business interpretations and recommendations.
- Improve the reporting layer with a consolidated business dashboard.

---


