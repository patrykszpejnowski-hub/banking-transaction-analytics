
# Banking Transaction Analytics

An end-to-end data analytics project simulating a banking transaction environment using PostgreSQL, Python, R and Tableau.

The project covers the complete data analytics lifecycle, from relational database design and synthetic data generation to statistical analysis, anomaly detection and interactive business intelligence reporting.

## Executive Dashboard

![Executive Dashboard](tableau/executive_overview.png)

The interactive Tableau workbook provides an overview of transaction volume, payment preferences, cash flow, transaction statuses and customer activity.

Available filters:
- Year
- Payment method
- Account type

## Project Objectives

- Design and implement a relational banking database.
- Generate and validate realistic synthetic transaction data.
- Analyze customer behavior and payment preferences.
- Identify spending patterns and transaction trends.
- Detect unusual transaction amounts.
- Apply statistical hypothesis testing.
- Develop an interactive business intelligence dashboard.

## Technologies

| Technology | Application |
|---|---|
| PostgreSQL | Database design, data storage and analytical queries |
| SQL | Joins, CTEs, window functions, aggregations and analytical views |
| Python | Data generation, validation, ETL and exploratory data analysis |
| Pandas & NumPy | Data manipulation and numerical analysis |
| Matplotlib & Seaborn | Data visualization |
| Faker | Synthetic data generation |
| R | Statistical analysis and hypothesis testing |
| ggplot2 | Statistical visualization |
| Tableau | Interactive dashboard and business intelligence |
| Draw.io | Entity-relationship diagram |

## Dataset

The dataset contains 100,000 synthetic banking transactions covering the period from January 2024 to November 2026.

| Entity | Records |
|---|---:|
| Transactions | 100,000 |
| Customers | 1,000 |
| Bank accounts | 1,500 |
| Merchants | 100 |
| Cities | 50 |
| Polish voivodeships | 16 |
| Payment methods | 4 |
| **Total database records** | **102,670** |

Supported payment methods:

- Card
- BLIK
- Bank Transfer
- ATM

The dataset includes customer demographics, geographical information, account types, merchant categories, transaction statuses and transaction directions.

All customer and transaction records are artificially generated. No real customer banking data is used.

## Database Architecture

The PostgreSQL database consists of seven related tables with primary keys, foreign keys, integrity constraints and indexes.

![Entity Relationship Diagram](database/erd.drawio.png)

The database also includes a dedicated analytical view, `transaction_details`, which combines transactional, customer, account, merchant and geographical information.

## Data Processing Pipeline

1. Relational database design
2. Synthetic data generation
3. Data quality validation
4. PostgreSQL data import
5. SQL business analysis
6. Python exploratory data analysis
7. R statistical analysis
8. Tableau data export
9. Interactive dashboard development

## SQL Analysis

The SQL component includes 20 analytical queries and view definitions covering:

- Transaction performance and success rates
- Incoming and outgoing cash flow
- Payment method popularity
- Customer activity and age segmentation
- Merchant category spending
- Merchant rankings
- Geographical transaction patterns
- Month-over-month growth
- Running totals and moving averages
- Z-score anomaly detection
- RFM customer segmentation
- Customer cohort analysis
- Analytical view creation

SQL techniques include:

- Common Table Expressions (CTEs)
- Window functions
- Conditional aggregation
- Multiple table joins
- Ranking functions
- LAG and NTILE functions
- Date and time transformations

[View SQL analysis](database/analysis.sql)

## Python Exploratory Data Analysis

Python was used to automate data generation, validation, database import and exploratory analysis.

The analysis includes:

- Data quality assessment
- Transaction amount distributions
- Payment method analysis
- Monthly transaction trends
- Cash flow analysis
- Customer demographic analysis
- Merchant spending patterns
- Pearson and Spearman correlations
- IQR-based anomaly detection

The Python analysis generates 23 visualizations and supporting CSV reports.

[View Python analysis](python/eda.py)

### Monthly Transaction Volume

![Monthly Transaction Volume](outputs/charts/07_monthly_transaction_amount.png)

### Payment Preferences by Age

![Payment Preferences](outputs/charts/13_payment_preferences_by_age.png)

### Correlation Analysis

![Pearson Correlation](outputs/charts/21_pearson_correlation.png)

## Statistical Analysis in R

R was used to investigate statistical relationships and differences within the dataset.

The statistical analysis includes:

- Descriptive statistics
- Shapiro-Wilk normality testing
- Q-Q plots
- Chi-square test of independence
- Cramer's V effect size
- Kruskal-Wallis test
- Dunn's post-hoc test with Holm correction
- Mann-Whitney U test
- Multiple linear regression
- Regression diagnostics
- Variance Inflation Factor (VIF)
- Robust standard errors
- Influential observation analysis using Cook's distance

A customer-level sample was used for selected statistical tests to reduce dependence between repeated transactions from the same customer.

[View R statistical analysis](r/statistical_analysis.R)

## Key Results

| Metric | Result |
|---|---:|
| Total transactions | 100,000 |
| Completed transactions | 97,063 |
| Failed transactions | 1,955 |
| Pending transactions | 982 |
| Transaction success rate | 97.06% |
| Completed transaction volume | PLN 64,712,356.32 |
| Incoming cash flow | PLN 39,054,736.60 |
| Outgoing cash flow | PLN 25,657,619.72 |
| Net customer cash flow | PLN 13,397,116.88 |
| Customers with completed transactions | 967 |
| Accounts with completed transactions | 1,420 |
| Most popular payment method | Card |
| IQR-based transaction anomalies | 8,144 |

## Key Findings

### Payment Preferences

Card payments were the most frequently used payment method, followed by BLIK, bank transfers and ATM transactions.

| Payment Method | Completed Transactions | Share |
|---|---:|---:|
| Card | 43,370 | 44.68% |
| BLIK | 25,199 | 25.96% |
| Bank Transfer | 20,168 | 20.78% |
| ATM | 8,326 | 8.58% |

### Customer Demographics

The chi-square test identified a statistically significant association between customer age group and payment method.

- Chi-square statistic: 113.93
- Degrees of freedom: 9
- P-value: < 0.001
- Cramer's V: 0.198

Younger customers demonstrated a higher preference for BLIK within the simulated dataset.
This association was intentionally introduced during synthetic data generation. The statistical test demonstrates the ability to recover predefined relationships within simulated data rather than discover new real-world patterns.

### Transaction Amounts

Transaction amounts exhibited a strongly right-skewed distribution. Bank transfers had substantially higher average transaction amounts than other payment methods.

### Correlation Analysis

Customer age showed a positive association with average transaction amount:

- Pearson correlation: 0.33
- Spearman correlation: 0.38

The relationship between customer age and transaction frequency was negligible.

### Anomaly Detection

The IQR method identified 8,144 unusually high completed transaction amounts, representing approximately 8.39% of completed transactions.

Anomalies are statistical outliers and should not be interpreted as confirmed fraudulent transactions.

## Repository Structure

    banking-transaction-analytics/
    |
    |-- database/
    |   |-- erd.drawio
    |   |-- erd.drawio.png
    |   |-- schema.sql
    |   |-- analysis.sql
    |
    |-- data/
    |   |-- Synthetic CSV datasets
    |
    |-- python/
    |   |-- generate_data.py
    |   |-- validate_data.py
    |   |-- import_data.py
    |   |-- eda.py
    |   |-- export_tableau.py
    |
    |-- r/
    |   |-- statistical_analysis.R
    |
    |-- outputs/
    |   |-- charts/
    |   |-- reports/
    |   |-- r_charts/
    |   |-- r_reports/
    |
    |-- tableau/
    |   |-- tableau_transactions.csv
    |   |-- banking_transaction_analytics.twb
    |   |-- executive_overview.png
    |
    |-- .gitignore
    |-- requirements.txt
    |-- README.md

## Installation and Reproduction

### Prerequisites

- Python
- PostgreSQL
- R and RStudio
- Tableau

### 1. Install Python dependencies

    pip install -r requirements.txt

### 2. Create the PostgreSQL database

Create an empty database named `banking_analytics` and execute:

    database/schema.sql

### 3. Generate and validate synthetic data

Run the following commands from the project root:

    python python/generate_data.py
    python python/validate_data.py

### 4. Import data into PostgreSQL

    python python/import_data.py

Provide your local PostgreSQL credentials when required.

### 5. Execute SQL analysis

Run `database/analysis.sql` in PostgreSQL, including the analytical view definition.

### 6. Run Python analysis

    python python/eda.py

### 7. Run R statistical analysis

Install the required R packages:

    install.packages(c(
    "DBI",
    "RPostgres",
    "tidyverse",
    "rstatix",
    "broom",
    "corrplot",
    "getPass",
    "coin",
    "lmtest",
    "car",
    "sandwich"
    ))

Open and execute `r/statistical_analysis.R` in RStudio from the project root.

### 8. Export data for Tableau

    python python/export_tableau.py

Open the Tableau workbook in the `tableau` directory to explore the interactive dashboard.
If Tableau cannot locate the data source, reconnect the workbook to `tableau/tableau_transactions.csv`.

## Business Applications

The analytical framework demonstrates how banking transaction data could support business decisions:

- **Customer segmentation:** Targeted marketing and retention strategies.
- **Payment channel optimization:** Understanding demographic payment preferences.
- **Risk monitoring:** Identifying unusual transactions for further investigation.
- **Customer retention:** Monitoring customer activity through cohort analysis.
- **Operational reporting:** Tracking transaction performance and cash flow.
- **Merchant analytics:** Identifying spending patterns across merchant categories.

These applications represent potential business use cases rather than recommendations derived from real banking data.

## Project Limitations

- The dataset is entirely synthetic.
- Observed relationships reflect the assumptions of the data generation process.
- Transaction growth may reflect simulated account opening and customer activity patterns.
- November 2026 represents an incomplete month.
- Statistical outliers are not confirmed fraud cases.
- Customer cash flow does not represent bank revenue or profitability.
- The findings should not be generalized to real banking populations.
- Cohorts are defined by the first observed completed transaction rather than the actual customer acquisition date.
- November 2026 is a partial observation month, which may affect monthly growth and cohort retention metrics.
- Anomaly detection performance cannot be evaluated against labeled anomalies.
- The regression model is explanatory rather than predictive.
- Synthetic customer birth dates depend on the execution date of the data generator. The original CSV datasets are included in the repository to ensure reproducibility of the published analytical results.

## Skills Demonstrated

- Relational database design
- SQL analytical programming
- Data engineering and ETL
- Data quality validation
- Exploratory data analysis
- Statistical hypothesis testing
- Customer segmentation
- Anomaly detection
- Business intelligence
- Data visualization
- Technical documentation

## Author

Patryk Szpejnowski

Economics graduate and Master's student in Data Analytics.

Interested in data analytics, business intelligence, SQL, Python and statistical modeling.
