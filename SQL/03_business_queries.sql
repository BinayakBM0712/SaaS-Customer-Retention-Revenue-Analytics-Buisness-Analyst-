-- =========================================================================
-- PROJECT: SaaS Customer Retention & Revenue Analytics (Clear BA Portfolio)
-- FILE: 03_business_queries.sql
-- PURPOSE: Advanced analytical business queries answering C-suite questions.
-- ENGINE COMPATIBILITY: PostgreSQL / DuckDB / SQLite (requires window functions)
-- =========================================================================

-- =========================================================================
-- Q1: How has Monthly Recurring Revenue (MRR) changed Month-over-Month (MoM)?
-- Business Value: Measures financial health, growth trajectory, and monthly velocity.
-- SQL Concepts: date functions, CTE, aggregation, window functions (LAG)
-- =========================================================================
WITH monthly_mrr AS (
    SELECT 
        -- Format transaction date to YYYY-MM
        STRFTIME('%Y-%m', transaction_date) as billing_month,
        SUM(amount) as mrr_amount,
        COUNT(DISTINCT subscription_id) as paying_customers
    FROM transactions
    WHERE payment_status = 'Paid'
    GROUP BY 1
),
mrr_growth AS (
    SELECT 
        billing_month,
        mrr_amount,
        paying_customers,
        -- Get previous month's MRR
        LAG(mrr_amount, 1) OVER (ORDER BY billing_month) as prev_mrr
    FROM monthly_mrr
)
SELECT 
    billing_month,
    mrr_amount as mrr,
    mrr_amount * 12 as arr, -- Annualized Run Rate (ARR)
    paying_customers,
    prev_mrr,
    -- Compute MoM growth percentage
    ROUND(
        ((mrr_amount - prev_mrr) / prev_mrr) * 100, 
        2
    ) as mom_growth_pct
FROM mrr_growth
ORDER BY billing_month;


-- =========================================================================
-- Q2: What is the Monthly Customer Churn Rate?
-- Business Value: High churn kills SaaS growth, measuring churn helps trace retention health.
-- SQL Concepts: CTE, Joins, CASE, Window Functions
-- =========================================================================
WITH active_subs_per_month AS (
    -- Cross join dates with subscriptions to see who was active in each calendar month
    SELECT 
        m.month_start,
        COUNT(DISTINCT s.customer_id) as active_customers
    FROM (
        -- Generate series of months (supported directly in DuckDB/PostgreSQL, or custom list)
        SELECT DISTINCT STRFTIME('%Y-%m-01', transaction_date) as month_start
        FROM transactions
    ) m
    LEFT JOIN subscriptions s 
      ON s.start_date <= m.month_start 
      AND (s.end_date IS NULL OR s.end_date >= m.month_start)
    GROUP BY 1
),
churned_subs_per_month AS (
    SELECT 
        STRFTIME('%Y-%m-01', end_date) as churn_month,
        COUNT(DISTINCT customer_id) as lost_customers
    FROM subscriptions
    WHERE status = 'Churned'
    GROUP BY 1
)
SELECT 
    a.month_start as billing_month,
    a.active_customers,
    COALESCE(c.lost_customers, 0) as lost_customers,
    -- Churn Rate = Lost Customers in Month / Active Customers in Previous Month
    ROUND(
        (COALESCE(c.lost_customers, 0) * 100.0) / 
        LAG(a.active_customers, 1) OVER (ORDER BY a.month_start),
        2
    ) as churn_rate_pct
FROM active_subs_per_month a
LEFT JOIN churned_subs_per_month c ON a.month_start = c.churn_month
ORDER BY billing_month;


-- =========================================================================
-- Q3: What do the Cohort Retention Curves look like? (Cohort Analysis)
-- Business Value: Visualizes user lifetime patterns. Compares retention by signup cohort.
-- SQL Concepts: CTE, Joins, Date math, Cohort Matrix
-- =========================================================================
WITH customer_cohorts AS (
    -- Find the signup (first transaction) date for each customer
    SELECT 
        customer_id,
        STRFTIME('%Y-%m', MIN(transaction_date)) as cohort_month
    FROM transactions t
    JOIN subscriptions s ON t.subscription_id = s.subscription_id
    GROUP BY customer_id
),
customer_activities AS (
    -- Find all months in which the customer paid
    SELECT DISTINCT
        s.customer_id,
        STRFTIME('%Y-%m', t.transaction_date) as activity_month
    FROM transactions t
    JOIN subscriptions s ON t.subscription_id = s.subscription_id
),
cohort_sizes AS (
    -- Size of each cohort (denominator)
    SELECT 
        cohort_month,
        COUNT(DISTINCT customer_id) as cohort_size
    FROM customer_cohorts
    GROUP BY cohort_month
),
retention_ledger AS (
    -- Calculate active customers per cohort per relative month index
    SELECT 
        c.cohort_month,
        a.activity_month,
        -- Calculate the difference in months between activity and signup cohort
        (CAST(SUBSTR(a.activity_month, 1, 4) AS INT) - CAST(SUBSTR(c.cohort_month, 1, 4) AS INT)) * 12 +
        (CAST(SUBSTR(a.activity_month, 6, 2) AS INT) - CAST(SUBSTR(c.cohort_month, 6, 2) AS INT)) as month_index,
        COUNT(DISTINCT c.customer_id) as active_customers
    FROM customer_cohorts c
    JOIN customer_activities a ON c.customer_id = a.customer_id
    GROUP BY 1, 2, 3
)
SELECT 
    r.cohort_month,
    s.cohort_size,
    r.month_index,
    r.active_customers,
    ROUND((r.active_customers * 100.0) / s.cohort_size, 2) as retention_pct
FROM retention_ledger r
JOIN cohort_sizes s ON r.cohort_month = s.cohort_month
WHERE r.month_index BETWEEN 0 AND 12 -- Look at first year of retention
ORDER BY r.cohort_month, r.month_index;


-- =========================================================================
-- Q4: What is the Customer Lifetime Value (CLV) and Average Revenue Per User (ARPU) by Segment?
-- Business Value: Shows which business segment (SMB, Mid-Market, Enterprise) has high LTV.
-- SQL Concepts: Joins, Aggregations, Arithmetic
-- =========================================================================
SELECT 
    c.segment,
    COUNT(DISTINCT c.customer_id) as total_customers,
    SUM(t.amount) as total_revenue,
    -- Average Revenue Per User (ARPU) - cumulative average
    ROUND(SUM(t.amount) / COUNT(DISTINCT c.customer_id), 2) as cumulative_arpu,
    -- Average subscription length in months (based on payments)
    ROUND(COUNT(t.transaction_id) * 1.0 / COUNT(DISTINCT c.customer_id), 1) as avg_tenure_months,
    -- Standard Customer Lifetime Value (CLV)
    ROUND(SUM(t.amount) / COUNT(DISTINCT c.customer_id), 2) as calculated_clv
FROM customers c
JOIN subscriptions s ON c.customer_id = s.customer_id
JOIN transactions t ON s.subscription_id = t.subscription_id
GROUP BY c.segment
ORDER BY calculated_clv DESC;


-- =========================================================================
-- Q5: Do we observe the Pareto Principle? (Top 20% Customers contributing 80% Revenue)
-- Business Value: Risk assessment. If a small cohort holds all revenue, churn is critical.
-- SQL Concepts: Window functions, Cumulative percentages, Ranking
-- =========================================================================
WITH customer_revenue AS (
    SELECT 
        c.customer_id,
        c.customer,
        c.segment,
        SUM(t.amount) as total_spent
    FROM customers c
    JOIN subscriptions s ON c.customer_id = s.customer_id
    JOIN transactions t ON s.subscription_id = t.subscription_id
    GROUP BY 1, 2, 3
),
revenue_ranked AS (
    SELECT 
        customer_id,
        customer,
        segment,
        total_spent,
        -- Cumulative sum of revenue ordered by top spenders
        SUM(total_spent) OVER (ORDER BY total_spent DESC) as cumulative_revenue,
        -- Total revenue across the company
        SUM(total_spent) OVER () as grand_total,
        -- Rank index
        ROW_NUMBER() OVER (ORDER BY total_spent DESC) as customer_rank,
        -- Total customer count
        COUNT(*) OVER () as total_customers
    FROM customer_revenue
)
SELECT 
    customer_rank,
    customer_id,
    customer,
    segment,
    total_spent,
    ROUND((total_spent * 100.0) / grand_total, 2) as rev_contribution_pct,
    ROUND((cumulative_revenue * 100.0) / grand_total, 2) as cumulative_rev_pct,
    ROUND((customer_rank * 100.0) / total_customers, 2) as cumulative_customer_pct
FROM revenue_ranked
ORDER BY customer_rank;


-- =========================================================================
-- Q6: Which Geographic Regions and Subscription Plans drive the most recurring revenue?
-- Business Value: Guides regional marketing allocation and pricing strategies.
-- SQL Concepts: Group by, Sum, Joins, Multi-dimensional aggregations
-- =========================================================================
WITH plan_region_revenue AS (
    SELECT 
        c.region,
        s.plan,
        COUNT(DISTINCT c.customer_id) as total_customers,
        SUM(t.amount) as recurring_revenue
    FROM customers c
    JOIN subscriptions s ON c.customer_id = s.customer_id
    JOIN transactions t ON s.subscription_id = t.subscription_id
    GROUP BY c.region, s.plan
)
SELECT 
    region,
    plan,
    total_customers,
    recurring_revenue,
    ROUND(recurring_revenue * 100.0 / SUM(recurring_revenue) OVER (), 2) as revenue_share_pct
FROM plan_region_revenue
ORDER BY recurring_revenue DESC;

