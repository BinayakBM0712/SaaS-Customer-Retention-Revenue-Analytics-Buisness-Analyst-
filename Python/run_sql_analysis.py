import os
import sqlite3
import pandas as pd

# Paths
SCHEMA_PATH = "SQL/01_schema.sql"
QUERIES_PATH = "SQL/03_business_queries.sql"

CLEANED_CUST_PATH = "Dataset/Cleaned/customers.csv"
CLEANED_SUB_PATH = "Dataset/Cleaned/subscriptions.csv"
CLEANED_TX_PATH = "Dataset/Cleaned/transactions.csv"

def run_sql_harness():
    print("Initializing in-memory database...")
    conn = sqlite3.connect(":memory:")
    
    # 1. Read and execute Schema DDL
    print(f"Executing schema from {SCHEMA_PATH}...")
    with open(SCHEMA_PATH, 'r') as f:
        schema_sql = f.read()
    conn.executescript(schema_sql)
    print("Schema created successfully.")
    
    # 2. Load cleaned data and map column names to match SQL schema
    print("Loading CSV files and mapping schema fields...")
    customers_df = pd.read_csv(CLEANED_CUST_PATH)
    subscriptions_df = pd.read_csv(CLEANED_SUB_PATH)
    transactions_df = pd.read_csv(CLEANED_TX_PATH)
    
    # Rename maps
    customers_rename = {
        'Customer ID': 'customer_id',
        'Customer': 'customer',
        'Contact Name': 'contact_name',
        'Segment': 'segment',
        'Industry': 'industry',
        'Country': 'country',
        'City': 'city',
        'Region': 'region',
        'Subregion': 'subregion',
        'Email': 'email'
    }
    
    subscriptions_rename = {
        'Subscription ID': 'subscription_id',
        'Customer ID': 'customer_id',
        'Plan': 'plan',
        'Monthly Fee': 'monthly_fee',
        'Start Date': 'start_date',
        'End Date': 'end_date',
        'Status': 'status'
    }
    
    transactions_rename = {
        'Transaction ID': 'transaction_id',
        'Subscription ID': 'subscription_id',
        'Transaction Date': 'transaction_date',
        'Amount': 'amount',
        'Payment Status': 'payment_status'
    }
    
    # Rename DataFrame columns
    customers_df = customers_df.rename(columns=customers_rename)
    subscriptions_df = subscriptions_df.rename(columns=subscriptions_rename)
    transactions_df = transactions_df.rename(columns=transactions_rename)
    
    # Write to SQLite
    customers_df.to_sql('customers', conn, if_exists='append', index=False)
    subscriptions_df.to_sql('subscriptions', conn, if_exists='append', index=False)
    transactions_df.to_sql('transactions', conn, if_exists='append', index=False)
    
    # Verify records counts
    print(f"  - Loaded {len(customers_df)} customers.")
    print(f"  - Loaded {len(subscriptions_df)} subscriptions.")
    print(f"  - Loaded {len(transactions_df)} transactions.")
    
    # 3. Load and parse business queries
    print(f"Loading business queries from {QUERIES_PATH}...")
    with open(QUERIES_PATH, 'r') as f:
        queries_sql = f.read()
        
    # Split queries by semicolon and strip comments/whitespace
    raw_queries = queries_sql.split(';')
    queries = []
    
    for raw_q in raw_queries:
        stripped = raw_q.strip()
        if not stripped:
            continue
        
        # Parse out query description or title from comments
        title = "Analytical Query"
        for line in stripped.split('\n'):
            if "Q1:" in line or "Q2:" in line or "Q3:" in line or "Q4:" in line or "Q5:" in line or "Q6:" in line:
                title = line.replace('--', '').strip()
                break
                
        queries.append((title, stripped))
        
    print(f"Parsed {len(queries)} business queries. Running execution...")
    
    # Create directory for SQL outputs
    os.makedirs("Dataset/Cleaned/SQL_Outputs", exist_ok=True)
    
    # Execute and display each query
    for idx, (title, sql_query) in enumerate(queries, 1):
        print("\n" + "="*80)
        print(f"QUERY {idx}: {title}")
        print("="*80)
        
        try:
            # Execute query and load into Pandas DataFrame
            res_df = pd.read_sql_query(sql_query, conn)
            
            # Print query shape and head
            print(f"Query returned {len(res_df)} rows.")
            print(res_df.head(15).to_string(index=False))
            
            # Save results as CSV
            out_name = title.lower().replace(' ', '_').replace(':', '').replace('?', '').replace('(', '').replace(')', '')
            out_path = f"Dataset/Cleaned/SQL_Outputs/q{idx}_{out_name[:40]}.csv"
            res_df.to_csv(out_path, index=False)
            print(f"Results saved to {out_path}")
            
        except Exception as e:
            print(f"Error executing query {idx}: {e}")
            print("SQL Statement was:")
            print(sql_query)
            
    conn.close()
    print("\nSQL Harness Execution Complete.")

if __name__ == "__main__":
    run_sql_harness()
