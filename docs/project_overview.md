# ORDERGUARD – Marketplace Operations & Customer Experience Intelligence

## 1. Project Overview

ORDERGUARD is an end-to-end data analytics project built using the Brazilian Olist E-Commerce Public Dataset.

The project analyzes marketplace operations, sales performance, customer experience, delivery efficiency, and seller performance to identify business patterns and generate actionable insights.

## 2. Business Objectives

- Analyze overall marketplace sales and order performance.
- Measure delivery performance and identify late deliveries.
- Understand customer satisfaction through review scores.
- Identify high-performing product categories and sellers.
- Analyze geographical distribution of customers and sellers.
- Build a structured data warehouse for reliable reporting.
- Develop interactive dashboards to support business decisions.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data preparation and quality analysis |
| Pandas | Data manipulation |
| MySQL 8.0 | Data warehouse |
| SQL | Database design and integrity audits |
| Power BI | Interactive dashboards |
| Git & GitHub | Version control and project deployment |
| VS Code | Development environment |

## 4. Project Workflow

1. Source dataset collection and inspection.
2. Data quality assessment and investigation.
3. Data cleaning and preparation using Python.
4. Dimension and fact table preparation.
5. MySQL warehouse schema creation.
6. Warehouse data loading and validation.
7. SQL integrity auditing.
8. Power BI data modelling and dashboard development.
9. Business insights and recommendations.

## 5. Data Warehouse Design

The warehouse uses a structured dimensional model containing:

**Dimension Tables**
- dim_customers
- dim_products
- dim_sellers
- dim_geolocation
- dim_date

**Fact Tables**
- fact_orders
- fact_order_items
- fact_payments
- fact_reviews

The design preserves the individual grain of each fact table to avoid incorrect aggregations and join fan-out.

## 6. Key Business Metrics

- Total Orders
- Total Sales
- Total Payments
- Delivered Orders
- Late Delivery Rate
- Average Customer Review Score
- Sales by Product Category
- Sales by Seller State
- Top Sellers by Sales and Orders

## 7. Key Analytical Findings

- The warehouse contains 570,954 records across nine tables.
- The prepared order dataset contains 99,441 orders.
- The eligible delivered-order population contains 96,470 orders.
- The late delivery rate is 8.11%.
- Total item sales are approximately R$13.59 million.
- Total payment records amount to approximately R$16.01 million.
- The average customer review score is 4.09 out of 5.
- Health & Beauty is the highest-selling product category in the analysis.
- São Paulo has the largest seller concentration and seller-state sales contribution.

## 8. Power BI Dashboard

The interactive Power BI report contains four analytical pages:

1. Executive Overview
2. Sales Analysis
3. Customer Experience
4. Seller Performance

These pages provide a consolidated view of marketplace performance and support business-focused analysis.

## 9. Data Quality and Validation

Data quality checks were performed to investigate:

- Missing values
- Duplicate records
- Primary and foreign key integrity
- Geolocation inconsistencies
- Unmatched geolocation records
- Review identifier anomalies
- Fact table grain and record consistency

The warehouse validation script completed with 14 passed checks, zero failed checks, and zero review warnings.

## 10. Business Value

ORDERGUARD demonstrates how raw e-commerce data can be transformed into a structured analytical warehouse and interactive business intelligence solution.

The project provides insights that can help marketplace stakeholders monitor operational performance, understand customer experience, evaluate seller contributions, and identify areas for improvement.

## 11. Dataset Source

Brazilian E-Commerce Public Dataset by Olist.

Source: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

**Note:** The original raw and processed datasets are maintained locally and excluded from this GitHub repository. They are not included in the project deployment.