# SaaS Customer Retention & Revenue Analytics

A production-quality Business Intelligence and Business Analytics case study modeled after a growing FinTech SaaS organization (similar to Clear, formerly ClearTax). This project demonstrates data modeling, SQL analytics, data cleaning pipelines in Python, Power BI specifications, and strategic decision support.

---

## 1. Executive Summary

This repository contains a complete, interview-ready portfolio case study exploring customer retention, churn drivers, and recurring subscription revenue for a B2B SaaS platform.

### Core Key Performance Indicators (KPIs)
*   **Monthly Recurring Revenue (MRR)**: **$21,811.00 / month** (as of final billing cycle: June 2026).
*   **Annual Recurring Revenue (ARR)**: **$261,732.00 / year**.
*   **Average Revenue Per User (ARPU)**: **$245.07 / month**.
*   **Cumulative Invoiced Revenue**: **$1,677,793.00**.
*   **Active Customer Base**: **89.9%** (89 out of 99 active subscribers).
*   **Lifetime Customer Churn Rate**: **10.1%** (10 churned subscribers, with an average tenure of 8.1 months).
*   **Revenue Concentration**: **Top 20% of customer spenders generate 65.64% of total revenue**, highlighting a critical risk.

---

## 2. Business Problem & Objectives

A rapidly expanding SaaS platform wants to move beyond basic transaction logs and build an enterprise-ready analytical framework. 

### Management Objectives
1.  **Identify High-Value Tiers**: Understand which plans and customer segments generate the highest recurring revenue and lifetime value.
2.  **Mitigate Concentration Risk**: Find the degree of revenue concentration (Pareto principle) among top spenders.
3.  **Trace Churn Behavior**: Identify which subscription plans and demographics have high churn rates.
4.  **Allocate Marketing CAC**: Align Customer Acquisition Cost (CAC) limits with regional Customer Lifetime Value (CLV).
5.  **Cohort Retention**: Evaluate month-on-month customer retention curves to spot renewal drop-offs.

---

## 3. Data Architecture & Relational Schema

This project utilizes a hybrid dataset structure:
- **Public Foundation**: Customer names, corporate industries, cities, countries, and segments are extracted from the public **AWS SaaS Sales Dataset** (9,994 transactions).
- **Relational Extensions (Generated)**: We constructed a normalized three-table Star Schema simulating a production SaaS database:
  - `customers` (Dimension - `Dim_Customer`): Client demographic details.
  - `subscriptions` (Dimension - `Dim_Subscription`): Activation dates, plan pricing, status (Active/Churned), and termination dates.
  - `transactions` (Fact - `Fact_Transaction`): Recurring monthly invoices (n=6,907) spanning from January 2020 to June 2026.

```
├── Dataset/
│   ├── Raw/
│   │   ├── aws_saas_sales.csv       # Public foundation dataset
│   │   ├── customers.csv            # Raw customer table with anomalies
│   │   ├── subscriptions.csv        # Raw subscription table with anomalies
│   │   └── transactions.csv         # Raw transaction logs with anomalies
│   └── Cleaned/
│       ├── customers.csv            # Cleaned customer profiles
│       ├── subscriptions.csv        # Cleaned subscription records
│       └── transactions.csv         # Cleaned invoice facts
```

---

## 4. Data Cleaning Pipeline

To showcase data warehouse cleaning capacity, we deliberately injected controlled anomalies in `Dataset/Raw/` and cleaned them programmatically via `Python/data_cleaning.py`.

*   **Deduplication**: Removed 5 duplicate customer registrations and 10 duplicate webhook transaction logs.
*   **Regional Imputation**: Mapped country headquarters to standardized geographical regions (e.g. United States -> North America) to replace null values.
*   **Regional Standardizing**: Casing errors (e.g. 'apac', 'APAC', 'asia pacific') were standardized to 'Asia-Pacific'.
*   **Plan Casing Standardizing**: Cleaned inconsistent string formats (e.g., 'BASIC', 'pro', 'enterprise') to standardized plans ('Basic', 'Professional', 'Enterprise').
*   **Outlier Treatment**: Linked transactions to their subscription contract parameters, correcting 43 anomalous negative refund and extreme billing amount adjustments ($5,000 billing errors) back to contract fees (Basic: $49/mo, Professional: $199/mo, Enterprise: $999/mo).

---

## 5. Repository Structure

```
SaaS-Customer-Retention-Revenue-Analytics/
├── Dataset/
│   ├── Raw/                      # Raw datasets with anomalies
│   └── Cleaned/                  # Cleaned datasets
│       └── SQL_Outputs/          # CSV results of analytical SQL queries
├── SQL/
│   ├── 01_schema.sql             # SQL DDL schemas and indexes
│   ├── 02_data_cleaning.sql      # SQL-based cleaning transformations
│   └── 03_business_queries.sql   # CTEs, Window functions, and Cohort matrices
├── Python/
│   ├── generate_data.py          # Relational generator & anomaly injector
│   ├── data_cleaning.py          # Data cleaning pipeline
│   ├── exploratory_analysis.py   # Cohort heatmaps, Pareto curves, and plots
│   └── kpi_analysis.py           # Programmatic SaaS KPI calculations
├── PowerBI/
│   ├── Dashboard_Design.md       # Star Schema definitions and DAX measures
│   └── Dashboard.png             # Completed Executive Dashboard mockup
├── README.md                     # Portfolio description
├── INTERVIEW_NOTES.md            # Technical & Business interview defense guide
├── Presentation.pptx             # Executive 10-slide pptx deck
├── requirements.txt              # Project library dependencies
└── LICENSE                       # MIT License
```

---

## 6. Business Insights (Data-Backed)

1.  **High-Tier Pricing Stickiness**: The Basic plan has the highest customer attrition rate (**18.0% churn**), while the Enterprise tier has a churn rate of only **3.0%**, showing that enterprise customers are highly sticky.
2.  **Extreme Revenue Concentration**: Enterprise subscriptions represent only **13.1% of accounts** but contribute a staggering **59.1% ($992k)** of cumulative revenue. In contrast, the Basic plan represents **48.5% of accounts** but contributes just **9.6% ($160k)** of revenue.
3.  **EMEA Leads Recurring Bookings**: EMEA contributes **42.0% ($705k)** of cumulative revenue, followed by APJ at **31.8% ($533k)** and AMER at **25.1% ($421k)**.
4.  **Segment Customer Lifetime Value**:
    *   **Enterprise Segment**: Average CLV = **$47,119.67** (tenure avg: 77.0 months).
    *   **Strategic Segment**: Average CLV = **$19,839.41** (tenure avg: 69.2 months).
    *   **SMB Segment**: Average CLV = **$7,193.73** (tenure avg: 68.1 months).

---

## 7. Business & Product Recommendations

1.  **Prioritize High-Value Customer Success**: Dedicate Relationship Managers to the top 20% of high-value spenders (such as Apple, Boeing) to defend the 65.6% revenue concentration.
2.  **Mitigate Basic Plan Attrition**: The average tenure of a churned customer is **8.1 months**. Introduce an annual subscription contract option with a 15% discount for Basic users to extend customer duration past the 8-month renewal cliff.
3.  **Optimize Customer Acquisition Costs (CAC)**: Reallocate sales and marketing budgets away from low-value, high-churn SMB segments and target Enterprise and Strategic prospects in EMEA and APAC, where the LTV returns are highest.
4.  **Establish Product Usage Triggers**: Integrate application logs to alert customer success managers when a client's tool usage falls below a critical threshold, enabling proactive relationship intervention.

---

## 8. Setup & Execution Guide

### Prerequisities
- Python 3.10 or higher.

### Installation
1. Clone this repository:
   ```bash
   git clone https://github.com/your-username/SaaS-Customer-Retention-Revenue-Analytics.git
   cd SaaS-Customer-Retention-Revenue-Analytics
   ```
2. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Execution Pipeline
1. Run the data generation script to download base transactional data and model raw tables:
   ```bash
   python Python/generate_data.py
   ```
2. Clean the raw data:
   ```bash
   python Python/data_cleaning.py
   ```
3. Verify and run the analytical SQL query suite (uses Python SQLite):
   ```bash
   python Python/run_sql_analysis.py
   ```
4. Perform exploratory data analysis and export visual dashboards:
   ```bash
   python Python/exploratory_analysis.py
   python Python/kpi_analysis.py
   ```
5. Compile the slide presentation deck:
   ```bash
   python generate_presentation.py
   ```

*Check [INTERVIEW_NOTES.md](file:///c:/Users/binay/OneDrive/Desktop/Data%20Analytics%20Projects/SaaS%20Customer%20Retention%20&%20Revenue%20Analytics_Clear%28Buisness%20Analyst%29/INTERVIEW_NOTES.md) for detailed technical breakdowns and interview defense answers.*
