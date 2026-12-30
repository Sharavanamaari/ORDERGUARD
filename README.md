# ORDERGUARD – Marketplace Operations & Customer Experience Intelligence

An end-to-end data analytics and business intelligence project analyzing e-commerce marketplace operations using Python, MySQL, SQL, and Power BI.

![Project](https://img.shields.io/badge/Project-Data%20Analytics-blue)
![Python](https://img.shields.io/badge/Python-Pandas-yellow)
![Database](https://img.shields.io/badge/Database-MySQL-orange)
![Visualization](https://img.shields.io/badge/Visualization-Power%20BI-yellow)

## Project Overview

ORDERGUARD transforms Brazilian e-commerce marketplace data into a structured data warehouse and interactive dashboards.

The project focuses on sales performance, delivery efficiency, customer satisfaction, geographical distribution, and seller performance.

## Business Objectives

- Evaluate marketplace sales and order performance.
- Monitor delivery efficiency and late delivery rates.
- Analyze customer satisfaction and review scores.
- Identify top-performing product categories and sellers.
- Understand customer and seller geographical distribution.
- Provide actionable insights through interactive dashboards.

## Technology Stack

| Technology | Application |
|---|---|
| Python | Data preparation and quality analysis |
| Pandas | Data manipulation |
| MySQL 8.0 | Data warehouse |
| SQL | Schema design and integrity audits |
| Power BI | Interactive dashboards |
| Git & GitHub | Version control |

## Project Architecture

1. Data collection and exploration
2. Data quality assessment
3. Data preparation using Python
4. Dimensional data warehouse design
5. MySQL warehouse loading
6. SQL integrity validation
7. Power BI data modelling
8. Dashboard development
9. Business insights and recommendations

## Data Warehouse

The warehouse contains nine tables.

**Dimension Tables**
- Customers
- Products
- Sellers
- Geolocation
- Date

**Fact Tables**
- Orders
- Order Items
- Payments
- Reviews

**Total warehouse records:** 570,954

## Power BI Dashboard

The report contains four pages:

1. Executive Overview
2. Sales Analysis
3. Customer Experience
4. Seller Performance

The dashboards provide interactive analysis of marketplace performance and customer experience.

## Key Business Findings

| Metric | Result |
|---|---:|
| Total Orders | 99,441 |
| Delivered Orders | 96,478 |
| Total Item Sales | R$13.59M |
| Total Payments | R$16.01M |
| Late Delivery Rate | 8.11% |
| Average Review Score | 4.09 / 5 |

**Additional findings:**
- Health & Beauty is the highest-selling product category.
- São Paulo leads seller concentration and seller-state sales.
- Five-star reviews represent the largest review-score group.

## Data Quality and Validation

The project includes checks for:
- Missing values and duplicate records
- Primary and foreign key integrity
- Geolocation anomalies
- Unmatched geographical records
- Review identifier anomalies
- Fact table grain and record consistency

Warehouse validation completed with 14 passed checks and zero failed checks.

## Repository Structure

```text
ORDERGUARD/
│
├── docs/
│   ├── data_model.md
│   ├── geolocation_quality_report.md
│   └── project_overview.md
│
├── sql/
│   ├── 01_create_warehouse_schema.sql
│   ├── 02_update_reviews_key.sql
│   └── 03_warehouse_integrity_audit.sql
│
├── src/
│   ├── Data preparation scripts
│   ├── Data quality analysis scripts
│   └── Warehouse validation scripts
│
├── ORDERGUARD.pbix
├── requirements.txt
├── README.md
└── .gitignore
```

## Dataset Source

Brazilian E-Commerce Public Dataset by Olist.

[Kaggle – Brazilian E-Commerce Public Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

**Note:** Raw and processed datasets are excluded from this repository. They are maintained locally.


## Project Status

<badge>Completed</badge>

- Data preparation
- Data quality investigation
- MySQL warehouse creation and loading
- Warehouse integrity validation
- Four-page Power BI dashboard
- Business insights and recommendations
- GitHub repository published

Successfully published on GitHub. Source code, Power BI dashboard, documentation, and dashboard screenshots are available.
## 📊 Power BI Dashboard

ORDERGUARD includes four interactive Power BI dashboard pages covering marketplace operations and customer experience.

### 1. Executive Overview
![Executive Overview](screenshots/executive_overview.png)

### 2. Sales Analysis
![Sales Analysis](screenshots/sales_analysis.png)

### 3. Customer Experience
![Customer Experience](screenshots/customer_experience.png)

### 4. Seller Performance
![Seller Performance](screenshots/seller_performance.png)

**Dashboard File:** [Download ORDERGUARD Power BI Dashboard](ORDERGUARD.pbix)

**Dashboard PDF:** [View Dashboard PDF](ORDERGUARD_Dashboard.pdf)