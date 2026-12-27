# Uzbekistan FX Analytics

An end-to-end data analytics project analyzing historical exchange rates published by the Central Bank of Uzbekistan.

## Project Overview

This project explores the exchange rate dynamics of USD, EUR, and RUB against the Uzbek sum (UZS) through automated data extraction, transformation, SQL-based analysis, and interactive Power BI reporting.

## Dataset

- Source: [Central Bank of Uzbekistan](https://cbu.uz/)
- Analysis period: 2024 – December 25, 2026
- Total analytical observations: 2,232
- Observations per currency: 744
- Currencies: USD, EUR, RUB

## Technology Stack

- Python
- Pandas
- PostgreSQL
- SQL
- Power BI Service
- DAX
- REST API
- Git

## Data Pipeline

Central Bank API → Python Extraction → Pandas Transformation → PostgreSQL → SQL Analytics → CSV → Power BI

The extraction pipeline implements automatic retries, checkpoint-based recovery, and duplicate detection. Transformed data is validated and loaded into PostgreSQL using upsert operations.

## Dashboard

### FX Overview

![FX Overview](dashboard/fx-overview.png)

### Currency Comparison

![Currency Comparison](dashboard/currency-comparison.png)

## Key Findings

| Currency | Latest Rate (UZS) | Period Change | Volatility |
|---|---:|---:|---:|
| RUB | 147.60 | +7.33% | 1.0415% |
| EUR | 12,942.77 | -5.17% | 0.5130% |
| USD | 12,106.23 | -2.00% | 0.2747% |

- RUB exhibited the highest exchange rate volatility, approximately 3.8 times higher than USD.
- USD demonstrated the lowest volatility among the analyzed currencies.
- RUB appreciated against the Uzbek soum over the analyzed period, while EUR and USD depreciated.
- Seven-day and thirty-day moving averages were used to identify underlying exchange rate trends.

## Analytical Techniques

- Exploratory Data Analysis
- Data Cleaning and Validation
- Common Table Expressions
- SQL Window Functions
- Moving Averages
- Base-100 Index Analysis
- Volatility Analysis
- DAX Measures
- Interactive KPI Reporting

## Reproduction

1. Install the dependencies from requirements.txt.
2. Create a PostgreSQL database named uzbekistan_banking_analytics.
3. Execute sql/schema.sql.
4. Copy .env.example to .env and configure database credentials.
5. Run src/extract.py, src/transform.py, and src/load.py in sequence.
6. Execute sql/advanced_analysis.sql and sql/export.sql.
7. Export the analytical dataset and import it into Power BI Service.

## Limitations

The analysis uses official historical exchange rates rather than market transaction prices. Volatility represents the sample standard deviation of percentage changes between consecutive available observations and is not annualized. The results are descriptive, not predictive.

## Author

**Fayoz Ubaydullayev**

Digital Economics Student | Data & Business Analytics

Tashkent University of Information Technologies