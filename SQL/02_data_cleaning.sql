-- =========================================================================
-- PROJECT: SaaS Customer Retention & Revenue Analytics (Clear BA Portfolio)
-- FILE: 02_data_cleaning.sql
-- PURPOSE: SQL transformations showing how data cleaning would be executed
--          directly inside a SQL Data Warehouse (e.g., Snowflake, BigQuery, DuckDB).
-- =========================================================================

-- 1. IDENTIFY AND REMOVE DUPLICATE CUSTOMER RECORDS
-- Demonstrates the use of window function ROW_NUMBER() inside a CTE to isolate duplicates.
WITH deduplicated_customers AS (
    SELECT 
        customer_id,
        customer,
        contact_name,
        segment,
        industry,
        country,
        city,
        region,
        subregion,
        email,
        -- Row number assigns '1' to the earliest entry per Customer ID, flagging subsequent duplicates
        ROW_NUMBER() OVER (
            PARTITION BY customer_id 
            ORDER BY customer_id -- In a real system, we might order by a last_modified timestamp
        ) as rn
    FROM customers
)
-- To load cleaned data, we would filter: WHERE rn = 1
SELECT 
    customer_id, customer, contact_name, segment, industry, 
    country, city, region, subregion, email
FROM deduplicated_customers
WHERE rn = 1;


-- 2. STANDARDIZE REGIONAL CASING AND IMPUTE MISSING REGIONS
-- Inconsistent casing (e.g., "APAC", "asia-pacific") is mapped to standard business regions.
-- NULL regions are imputed based on the headquarters Country mapping.
SELECT 
    customer_id,
    customer,
    contact_name,
    segment,
    country,
    city,
    -- Standardizing inconsistent regional inputs
    CASE 
        -- Impute NULL / empty regions using Country mappings
        WHEN region IS NULL OR TRIM(region) = '' OR LOWER(region) = 'nan' THEN 
            CASE 
                WHEN country = 'United States' THEN 'North America'
                WHEN country = 'Australia' THEN 'Asia-Pacific'
                WHEN country = 'United Kingdom' THEN 'Europe'
                WHEN country = 'Brazil' THEN 'Latin America'
                ELSE 'Unknown'
            END
        -- Map inconsistent naming conventions
        WHEN LOWER(TRIM(region)) IN ('north america', 'na', 'north america ') THEN 'North America'
        WHEN LOWER(TRIM(region)) IN ('europe', 'eu') THEN 'Europe'
        WHEN LOWER(TRIM(region)) IN ('asia-pacific', 'apac', 'asia pacific') THEN 'Asia-Pacific'
        WHEN LOWER(TRIM(region)) IN ('latin america', 'latam') THEN 'Latin America'
        ELSE INITCAP(TRIM(region))
    END as standardized_region,
    email
FROM customers;


-- 3. STANDARD SUBSCRIPTION PLAN CASING AND FEES
-- Standardizes plans (e.g., "pro" -> "Professional", "BASIC" -> "Basic") and resets fees.
SELECT 
    subscription_id,
    customer_id,
    CASE 
        WHEN LOWER(TRIM(plan)) IN ('basic', 'basic ') THEN 'Basic'
        WHEN LOWER(TRIM(plan)) IN ('pro', 'professional') THEN 'Professional'
        WHEN LOWER(TRIM(plan)) IN ('enterprise') THEN 'Enterprise'
        ELSE INITCAP(TRIM(plan))
    END as standardized_plan,
    -- Match the normalized fee to plan tier to ensure billing integrity
    CASE 
        WHEN LOWER(TRIM(plan)) IN ('basic', 'basic ') THEN 49.00
        WHEN LOWER(TRIM(plan)) IN ('pro', 'professional') THEN 199.00
        WHEN LOWER(TRIM(plan)) IN ('enterprise') THEN 999.00
        ELSE monthly_fee 
    END as standardized_fee,
    start_date,
    end_date,
    status
FROM subscriptions;


-- 4. IDENTIFY AND CLEAN TRANSACTION OUTLIERS / DUPLICATE INVOICES
-- Transaction fact table is cleaned by deduplicating records (ROW_NUMBER) and joining 
-- subscriptions to reset billing errors back to their standardized pricing rates.
WITH deduplicated_transactions AS (
    SELECT 
        transaction_id,
        subscription_id,
        transaction_date,
        amount,
        payment_status,
        ROW_NUMBER() OVER (
            PARTITION BY transaction_id 
            ORDER BY transaction_date
        ) as rn
    FROM transactions
),
cleaned_fees AS (
    -- Reference cleaned subscription plan fees
    SELECT 
        s.subscription_id,
        CASE 
            WHEN LOWER(TRIM(s.plan)) IN ('basic', 'basic ') THEN 49.00
            WHEN LOWER(TRIM(s.plan)) IN ('pro', 'professional') THEN 199.00
            WHEN LOWER(TRIM(s.plan)) IN ('enterprise') THEN 999.00
            ELSE s.monthly_fee 
        END as theoretical_fee
    FROM subscriptions s
)
SELECT 
    t.transaction_id,
    t.subscription_id,
    t.transaction_date,
    -- If amount is negative, zero, or incorrect, reset it to the correct plan fee
    CASE 
        WHEN t.amount <= 0 OR ABS(t.amount - cf.theoretical_fee) > 1.0 THEN cf.theoretical_fee
        ELSE t.amount
    END as corrected_amount,
    -- Adjust payment status accordingly
    CASE 
        WHEN t.amount <= 0 OR ABS(t.amount - cf.theoretical_fee) > 1.0 THEN 'Paid'
        ELSE t.payment_status
    END as corrected_payment_status
FROM deduplicated_transactions t
INNER JOIN cleaned_fees cf ON t.subscription_id = cf.subscription_id
WHERE t.rn = 1;
