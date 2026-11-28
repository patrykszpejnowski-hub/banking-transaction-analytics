
# Banking Transaction Analytics

An end-to-end data analytics project simulating a banking transaction environment using PostgreSQL, Python, R and Tableau.

The project covers the complete data analytics lifecycle, from relational database design and synthetic data generation to statistical analysis, anomaly detection and interactive business intelligence reporting.

## Executive Dashboard

![Executive Dashboard](tableau/executive_overview.png)

The interactive Tableau workbook provides an overview of transaction volume, payment preferences, cash flow, transaction statuses and customer activity.

Download the [packaged Tableau workbook](tableau/banking_transaction_analytics.twbx) to explore the dashboard locally in a compatible version of Tableau. The package includes its local data source.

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

The SQL component includes 19 analytical queries and one analytical view definition covering:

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

The Python analysis generates 23 visualizations and 11 supporting CSV reports.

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

The R analysis generates 8 visualizations, 18 CSV reports and a session information file.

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
    |   |-- banking_transaction_analytics.twbx
    |   |-- executive_overview.png
    |
    |-- .env.example
    |-- banking-transaction-analytics.Rproj
    |-- .gitignore
    |-- requirements.txt
    |-- README.md

## Installation and Reproduction

### Prerequisites

- Python 3.14 (development environment)
- PostgreSQL 18
- R and RStudio (R package versions are documented in [session_info.txt](outputs/r_reports/session_info.txt))
- A compatible version of Tableau to open the packaged workbook

The published CSV datasets and analytical outputs are included in the repository. To reproduce the published results, use the existing files in `data/` rather than regenerating them. Run the commands below from the project root.

### 1. Clone the repository and install Python dependencies

```powershell
git clone https://github.com/patrykszpejnowski-hub/banking-transaction-analytics.git
cd banking-transaction-analytics
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

The commands above use Windows PowerShell. On macOS or Linux, use `.venv/bin/python` instead of `.venv\Scripts\python.exe`. For subsequent commands, activate the virtual environment or use its Python executable directly.

### 2. Configure the database connection

Copy `.env.example` to `.env` in the project root:

```powershell
Copy-Item .env.example .env
```

On macOS or Linux, use `cp .env.example .env`.

Adjust the settings to match your local PostgreSQL instance:

```dotenv
DB_HOST=localhost
DB_PORT=5432
DB_NAME=banking_analytics
DB_USER=postgres
```

Python and R use these shared settings. Database passwords are requested interactively and should not be stored in the repository. The `.env` file is excluded from Git.

### 3. Create the PostgreSQL database

Start PostgreSQL and create an empty database matching `DB_NAME` (default: `banking_analytics`). Connect to that database using pgAdmin or psql and execute the contents of [database/schema.sql](database/schema.sql).

### 4. Validate the published synthetic data

```bash
python python/validate_data.py
```

Optional: to generate a new synthetic dataset, run `python python/generate_data.py` before validation. This overwrites the CSV datasets in `data/` and may produce different analytical results because customer birth dates depend on the execution date. Keep the original CSV files to reproduce the published results.

### 5. Import data into PostgreSQL

```bash
python python/import_data.py
```

Enter your PostgreSQL password when prompted. The import script expects empty target tables.

### 6. Execute SQL analysis

Run [database/analysis.sql](database/analysis.sql) in the configured PostgreSQL database, including the `transaction_details` view definition at the end of the file. This view must exist before running Python EDA, R analysis or the Tableau export.

### 7. Run Python analysis

```bash
python python/eda.py
```

The script saves visualizations to `outputs/charts/` and CSV reports to `outputs/reports/`.

### 8. Run R statistical analysis

Install the required R packages:

```r
install.packages(c(
  "DBI", "RPostgres", "tidyverse", "rstatix", "broom",
  "corrplot", "getPass", "coin", "lmtest", "car", "sandwich"
))
```

Open `banking-transaction-analytics.Rproj` in RStudio. Ensure that the working directory is the project root (`getwd()`), then run:

```r
source("r/statistical_analysis.R")
```

Enter your PostgreSQL password when prompted. The script saves visualizations to `outputs/r_charts/` and reports to `outputs/r_reports/`.

### 9. Explore or refresh the Tableau dashboard

Open [banking_transaction_analytics.twbx](tableau/banking_transaction_analytics.twbx) in Tableau. The packaged workbook contains the published data and does not require a live PostgreSQL connection for viewing.

To regenerate the Tableau source CSV after running the analysis:

```bash
python python/export_tableau.py
```

The export is saved to `tableau/tableau_transactions.csv`. To use regenerated data in Tableau, reconnect or replace the workbook's data source with this CSV, refresh any extract and save a new packaged workbook. Exporting the CSV alone does not update the existing packaged workbook.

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
