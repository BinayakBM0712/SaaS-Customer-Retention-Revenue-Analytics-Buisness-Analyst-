-- =========================================================================
-- PROJECT: SaaS Customer Retention & Revenue Analytics (Clear BA Portfolio)
-- FILE: 01_schema.sql
-- PURPOSE: Production DDL schema definition for relational database tables
-- ENGINE COMPATIBILITY: PostgreSQL / DuckDB / SQLite
-- =========================================================================

-- DROP TABLES IF THEY EXIST TO ENSURE REPRODUCIBILITY
DROP TABLE IF EXISTS transactions;
DROP TABLE IF EXISTS subscriptions;
DROP TABLE IF EXISTS customers;

-- 1. CUSTOMERS DIMENSION TABLE
-- Stores firmographic, demographic, and contact metadata for unique SaaS clients.
CREATE TABLE customers (
    customer_id VARCHAR(50) PRIMARY KEY,      -- Unique identifier (CS-XXXXX)
    customer VARCHAR(150) NOT NULL,            -- Corporate client / company name
    contact_name VARCHAR(150) NOT NULL,        -- Primary contact person
    segment VARCHAR(50) NOT NULL,             -- Business segment (SMB, Strategic, Enterprise)
    industry VARCHAR(100) NOT NULL,           -- Industry vertical (Finance, Healthcare, Tech, etc.)
    country VARCHAR(100) NOT NULL,            -- Client headquarters country
    city VARCHAR(100) NOT NULL,               -- City of operation
    region VARCHAR(100) NOT NULL,             -- Standardized geographic region (North America, Europe, etc.)
    subregion VARCHAR(100),                   -- Local subregion (US East, US West, UK, etc.)
    email VARCHAR(255) UNIQUE                 -- Standardized business email address
);

-- 2. SUBSCRIPTIONS DIMENSION TABLE
-- Captures subscription metadata, pricing tiers, signup dates, and retention statuses.
CREATE TABLE subscriptions (
    subscription_id VARCHAR(50) PRIMARY KEY,   -- Unique subscription identifier (SUB-XXXXX)
    customer_id VARCHAR(50) NOT NULL,         -- Foreign key referencing customers
    plan VARCHAR(50) NOT NULL,                 -- Standardized plan tier (Basic, Professional, Enterprise)
    monthly_fee DECIMAL(10, 2) NOT NULL,       -- Recurring monthly billing rate in USD
    start_date DATE NOT NULL,                  -- Date subscription was activated (15 days pre-first order)
    end_date DATE,                             -- Date subscription was terminated (churned). NULL if active.
    status VARCHAR(50) NOT NULL,               -- Current subscription status (Active, Churned)
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

-- 3. TRANSACTIONS FACT TABLE
-- Granular ledger recording monthly recurring revenue (MRR) invoices and payment statuses.
CREATE TABLE transactions (
    transaction_id VARCHAR(50) PRIMARY KEY,    -- Unique transaction identifier (TX-XXXXXX)
    subscription_id VARCHAR(50) NOT NULL,      -- Foreign key referencing subscriptions
    transaction_date DATE NOT NULL,            -- Invoice billing date
    amount DECIMAL(10, 2) NOT NULL,            -- Amount invoiced / paid in USD
    payment_status VARCHAR(50) NOT NULL,       -- Status of invoice (Paid, Refunded, Failed)
    FOREIGN KEY (subscription_id) REFERENCES subscriptions(subscription_id)
);

-- CREATE INDEXES FOR ANALYTICAL PERFORMANCE OPTIMIZATION
-- Indexes reduce search complexity from O(N) to O(log N) for common analytics queries (joins & filters).
CREATE INDEX idx_customers_segment ON customers(segment);
CREATE INDEX idx_customers_region ON customers(region);
CREATE INDEX idx_subscriptions_customer ON subscriptions(customer_id);
CREATE INDEX idx_subscriptions_status ON subscriptions(status);
CREATE INDEX idx_transactions_subscription ON transactions(subscription_id);
CREATE INDEX idx_transactions_date ON transactions(transaction_date);
