# Power BI Executive Dashboard: Technical Design Specification

This document details the data architecture, data modeling schema, user experience (UX) layout, and DAX metric formulas required to build the **SaaS Customer Retention & Revenue Analytics** dashboard in Power BI.

---

## 1. Data Model Architecture (Star Schema)

The dashboard is structured around a standard Kimball-style **Star Schema** to ensure high-performance analytical slicing, optimal memory consumption, and clean DAX calculations.

```mermaid
erDiagram
    customers ||--o{ subscriptions : "customer_id (1:N)"
    subscriptions ||--o{ transactions : "subscription_id (1:N)"
    calendar ||--o{ transactions : "date_key (1:N)"
    calendar ||--o{ subscriptions : "start_date / end_date"
```

### Table Relationships & Cardialities
1. **`customers` (Dimension - `Dim_Customer`)**
   - **Primary Key**: `customer_id`
   - **Relationship**: `1 : N` (One-to-Many) with `subscriptions` on `customer_id`.
   - **Filter Direction**: Single (Customers filters Subscriptions).

2. **`subscriptions` (Dimension - `Dim_Subscription`)**
   - **Primary Key**: `subscription_id`
   - **Relationship**: `1 : N` (One-to-Many) with `transactions` on `subscription_id`.
   - **Filter Direction**: Single (Subscriptions filters Transactions).

3. **`transactions` (Fact - `Fact_Transaction`)**
   - **Primary Key**: `transaction_id`
   - **Relationship**: Receives filters from `subscriptions` and the Date dimension.

4. **`Dim_Calendar` (Date Table)**
   - Generated dynamically in Power BI using DAX to allow date-slicing and time-intelligence.
   - **Relationship**: `1 : N` on `date` to `transactions[transaction_date]`.

---

## 2. Dynamic DAX Measures

These formulas are standardized, optimized, and ready to copy-paste directly into Power BI.

### A. Core Financial KPIs

#### Monthly Recurring Revenue (MRR)
```dax
MRR = 
CALCULATE(
    SUM(transactions[amount]),
    transactions[payment_status] = "Paid"
)
```

#### Annual Recurring Revenue (ARR)
```dax
ARR = [MRR] * 12
```

#### Average Revenue Per User (ARPU)
```dax
ARPU = 
DIVIDE(
    [MRR],
    [Active Customers],
    0
)
```

---

### B. Customer Retention & Churn KPIs

#### Total Customers (All-Time)
```dax
Total Customers = DISTINCTCOUNT(customers[customer_id])
```

#### Active Customers
```dax
Active Customers = 
CALCULATE(
    DISTINCTCOUNT(subscriptions[customer_id]),
    subscriptions[status] = "Active"
)
```

#### Churned Customers
```dax
Churned Customers = 
CALCULATE(
    DISTINCTCOUNT(subscriptions[customer_id]),
    subscriptions[status] = "Churned"
)
```

#### Churn Rate (%)
*Measures the proportion of the active subscriber base lost in a given period.*
```dax
Monthly Churn Rate = 
VAR LostCustomers = [Churned Customers]
VAR ActiveBase = CALCULATE(DISTINCTCOUNT(subscriptions[customer_id]))
RETURN
DIVIDE(LostCustomers, ActiveBase, 0)
```

#### Customer Lifetime Value (CLV)
*Theoretical lifetime value based on ARPU and Churn Rate.*
```dax
Calculated CLV = 
DIVIDE(
    [ARPU],
    [Monthly Churn Rate],
    0
)
```

---

### C. Cohort Retention Analysis
This measure calculates active users relative to their signup cohort month index.

```dax
Cohort Retention % = 
VAR CurrentMonthIndex = SELECTEDVALUE('Month Index'[Index])
VAR CohortStartMonth = SELECTEDVALUE(customers[cohort_month])
VAR CohortSize = [Cohort Customer Count]
VAR ActiveInMonth = 
    CALCULATE(
        DISTINCTCOUNT(transactions[subscription_id]),
        USERELATIONSHIP(transactions[transaction_date], Dim_Calendar[Date]),
        'Month Index'[Index] = CurrentMonthIndex
    )
RETURN
DIVIDE(ActiveInMonth, CohortSize, 0)
```

---

## 3. Visual Layout & UX Design System

To match enterprise standards, the dashboard follows a strict visual hierarchy, responsive layout grid, and high-contrast professional color palette.

### Design Elements
- **Color Theme**:
  - **Primary**: `#2B4C7E` (Navy / Corporate Slate) - Headers, major visual bounds
  - **Secondary**: `#2A9D8F` (Teal) - Highlighting growth, active components
  - **Accent**: `#E76F51` (Coral) - Warnings, churn highlights, call-out points
  - **Background**: `#F4F6F9` (Soft Grey / Light dashboard canvas)
- **Typography**:
  - **Headers**: Segoe UI Semibold (14-16pt)
  - **KPI Numbers**: Segoe UI Bold (24-28pt)
  - **Body text**: Segoe UI (9-10pt)
- **Layout Organization**:
  - **Top Row**: 5 KPI Cards (Total Revenue, ARR, Average CLV, Churn Rate, Active Customers).
  - **Left Column**: Interactive filters (Slicers for Region, Plan, Customer Segment, and Date range).
  - **Center Top**: MRR growth line chart (time series).
  - **Center Bottom**: Cohort Retention Heatmap (signup cohort vs relative months).
  - **Right Column**: Geographic revenue distribution and Plan contribution breakdown.
