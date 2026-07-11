import os
import urllib.request
import pandas as pd
import numpy as np
import datetime

# Ensure directories exist
os.makedirs("Dataset/Raw", exist_ok=True)
os.makedirs("Dataset/Cleaned", exist_ok=True)

PUBLIC_DATASET_URL = "https://raw.githubusercontent.com/kevinjuwantoro/AWS-SaaS-Sales-Data-Analysis/master/SaaS-Sales.csv"
RAW_SaaS_SALES_PATH = "Dataset/Raw/aws_saas_sales.csv"

def download_public_dataset():
    """Downloads the AWS SaaS Sales dataset from GitHub. Falls back to synthetic generation if offline."""
    print("Attempting to download public AWS SaaS Sales dataset...")
    try:
        urllib.request.urlretrieve(PUBLIC_DATASET_URL, RAW_SaaS_SALES_PATH)
        print(f"Successfully downloaded public dataset to {RAW_SaaS_SALES_PATH}")
        return True
    except Exception as e:
        print(f"Network download failed: {e}. Generating high-fidelity mock public dataset locally to maintain offline support...")
        generate_mock_aws_saas_sales()
        return False

def generate_mock_aws_saas_sales():
    """Generates mock AWS SaaS Sales dataset in case of download failure."""
    np.random.seed(42)
    n_records = 5000
    
    segments = ['SMB', 'Strategic', 'Enterprise']
    regions = ['North America', 'Europe', 'Asia-Pacific', 'Latin America']
    subregions = ['US East', 'US West', 'UK', 'DACH', 'APAC East', 'LATAM South']
    products = ['Chat', 'Support', 'Marketing', 'Analytics', 'Enterprise Search', 'Contact Center', 'Document Signing']
    industries = ['Finance', 'Healthcare', 'Technology', 'Retail', 'Education', 'Energy']
    
    first_names = ['John', 'Jane', 'Michael', 'Emily', 'David', 'Sarah', 'James', 'Jessica', 'Robert', 'Karen']
    last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis', 'Rodriguez', 'Martinez']
    companies = ['Acme Corp', 'Globex', 'Initech', 'Umbrella Corp', 'Hooli', 'Vehement Capital', 'Massive Dynamic']
    
    data = []
    start_date = datetime.date(2024, 1, 1)
    
    for i in range(1, n_records + 1):
        row_id = i
        order_id = f"OD-{np.random.randint(100000, 999999)}"
        order_days = np.random.randint(0, 900)
        order_date = start_date + datetime.timedelta(days=order_days)
        
        customer_num = np.random.randint(1, 400)
        customer_id = f"CS-{10000 + customer_num}"
        contact_name = f"{np.random.choice(first_names)} {np.random.choice(last_names)}"
        customer_company = f"{np.random.choice(companies)} {customer_num}"
        
        segment = np.random.choice(segments, p=[0.6, 0.3, 0.1])
        region = np.random.choice(regions, p=[0.5, 0.25, 0.15, 0.10])
        subregion = np.random.choice(subregions)
        country = 'United States' if region == 'North America' else ('United Kingdom' if region == 'Europe' else ('Australia' if region == 'Asia-Pacific' else 'Brazil'))
        city = 'Chicago' if region == 'North America' else ('London' if region == 'Europe' else ('Sydney' if region == 'Asia-Pacific' else 'Sao Paulo'))
        industry = np.random.choice(industries)
        
        product = np.random.choice(products)
        sales = round(float(np.random.exponential(scale=200.0) + 10.0), 2)
        quantity = int(np.random.randint(1, 10))
        discount = round(float(np.random.choice([0.0, 0.1, 0.2, 0.3, 0.5], p=[0.6, 0.2, 0.1, 0.05, 0.05])), 2)
        profit = round(sales * (0.3 - discount), 2)
        
        data.append([
            row_id, order_id, order_date.strftime('%m/%d/%Y'), order_date.strftime('%Y%m%d'),
            contact_name, country, city, region, subregion, customer_company, customer_id,
            industry, segment, product, "Standard License", sales, quantity, discount, profit
        ])
        
    df = pd.DataFrame(data, columns=[
        'Row ID', 'Order ID', 'Order Date', 'Date Key', 'Contact Name',
        'Country', 'City', 'Region', 'Subregion', 'Customer', 'Customer ID',
        'Industry', 'Segment', 'Product', 'License', 'Sales', 'Quantity', 'Discount', 'Profit'
    ])
    df.to_csv(RAW_SaaS_SALES_PATH, index=False)
    print(f"Generated mock AWS SaaS Sales dataset at {RAW_SaaS_SALES_PATH}")

def create_relational_schema():
    """Builds the relational raw tables: customers, subscriptions, and transactions with anomalies."""
    print("Building relational tables from public dataset...")
    
    # Load public dataset
    df = pd.read_csv(RAW_SaaS_SALES_PATH)
    
    # Standardize dates
    df['Order Date'] = pd.to_datetime(df['Order Date'], format='mixed')
    
    # --- 1. CUSTOMERS TABLE ---
    # Extract unique customers based on Customer ID
    cust_df = df.groupby('Customer ID').agg({
        'Customer': 'first',
        'Contact Name': 'first',
        'Segment': 'first',
        'Industry': 'first',
        'Country': 'first',
        'City': 'first',
        'Region': 'first',
        'Subregion': 'first'
    }).reset_index()
    
    # Inject email addresses logically
    cust_df['Email'] = cust_df['Contact Name'].apply(lambda x: f"{str(x).lower().replace(' ', '.')}@example.com" if pd.notna(x) else "")
    
    # Inject Data Quality Issues in Customers:
    # A. Inconsistent casing in regions for ~8% of entries
    anomaly_regions = {
        'North America': ['north america', 'NA', 'North America '],
        'Europe': ['europe', 'EU', 'Europe'],
        'Asia-Pacific': ['asia-pacific', 'APAC', 'Asia Pacific'],
        'Latin America': ['latin america', 'LATAM', 'Latin America']
    }
    
    np.random.seed(42)
    for idx, row in cust_df.iterrows():
        if np.random.rand() < 0.08:  # 8% chance of regional casing error
            actual_region = row['Region']
            if pd.notna(actual_region) and actual_region in anomaly_regions:
                cust_df.at[idx, 'Region'] = np.random.choice(anomaly_regions[actual_region])
            
    # B. Missing emails for ~3% of entries
    cust_df.loc[cust_df.sample(frac=0.03, random_state=42).index, 'Email'] = np.nan
    
    # C. Missing region values for ~2% of entries
    cust_df.loc[cust_df.sample(frac=0.02, random_state=24).index, 'Region'] = np.nan
    
    # D. Duplicate rows in customer records (~5 duplicate customer rows)
    duplicates = cust_df.sample(n=5, random_state=12).copy()
    cust_df = pd.concat([cust_df, duplicates], ignore_index=True)
    
    # Save raw customers
    cust_df.to_csv("Dataset/Raw/customers.csv", index=False)
    print("Raw Customers table created with anomalies.")

    # --- 2. SUBSCRIPTIONS TABLE ---
    unique_cust_ids = df['Customer ID'].dropna().unique()
    
    # Generate subscription information
    sub_data = []
    np.random.seed(99)
    
    plans = {
        'Basic': {'fee': 49.00},
        'Professional': {'fee': 199.00},
        'Enterprise': {'fee': 999.00}
    }
    
    for cust_id in unique_cust_ids:
        # Get customer segment
        cust_row = df[df['Customer ID'] == cust_id].iloc[0]
        segment = cust_row['Segment']
        
        # Select plan based on segment probabilities
        if segment == 'SMB':
            plan_name = np.random.choice(['Basic', 'Professional', 'Enterprise'], p=[0.75, 0.22, 0.03])
        elif segment == 'Strategic':
            plan_name = np.random.choice(['Basic', 'Professional', 'Enterprise'], p=[0.15, 0.70, 0.15])
        else: # Enterprise
            plan_name = np.random.choice(['Basic', 'Professional', 'Enterprise'], p=[0.05, 0.35, 0.60])
            
        monthly_fee = plans[plan_name]['fee']
        
        # Get subscription start date (earliest transaction date - 15 days)
        cust_tx = df[df['Customer ID'] == cust_id]
        min_tx_date = cust_tx['Order Date'].min()
        start_date = min_tx_date - pd.Timedelta(days=15)
        
        # Determine Status and End Date (Churn)
        churn_prob = 0.18 if plan_name == 'Basic' else (0.08 if plan_name == 'Professional' else 0.03)
        is_churned = np.random.rand() < churn_prob
        
        max_date = pd.to_datetime('2026-06-30')
        
        if is_churned:
            duration_months = np.random.randint(3, 18)
            end_date = start_date + pd.DateOffset(months=duration_months)
            if end_date > max_date:
                status = 'Active'
                end_date = pd.NaT
            else:
                status = 'Churned'
        else:
            status = 'Active'
            end_date = pd.NaT
            
        # Introduce casing anomalies in subscription plan names (e.g., "BASIC", "basic", "pro")
        raw_plan_name = plan_name
        if np.random.rand() < 0.05:
            if plan_name == 'Basic':
                raw_plan_name = 'BASIC'
            elif plan_name == 'Professional':
                raw_plan_name = 'pro'
            elif plan_name == 'Enterprise':
                raw_plan_name = 'enterprise'
                
        # Handle string conversion safely
        str_cust_id = str(cust_id)
        suffix = str_cust_id.split('-')[1] if '-' in str_cust_id else str_cust_id
        sub_id = f"SUB-{suffix}"
        
        sub_data.append([
            sub_id, cust_id, raw_plan_name, monthly_fee,
            start_date.strftime('%Y-%m-%d'),
            end_date.strftime('%Y-%m-%d') if pd.notna(end_date) else None,
            status
        ])
        
    sub_df = pd.DataFrame(sub_data, columns=[
        'Subscription ID', 'Customer ID', 'Plan', 'Monthly Fee', 'Start Date', 'End Date', 'Status'
    ])
    
    sub_df.to_csv("Dataset/Raw/subscriptions.csv", index=False)
    print("Raw Subscriptions table created with anomalies.")

    # --- 3. TRANSACTIONS TABLE (BILLING LEDGER) ---
    tx_data = []
    tx_id_counter = 100000
    np.random.seed(77)
    
    max_date = pd.to_datetime('2026-06-30')
    
    for idx, row in sub_df.iterrows():
        sub_id = row['Subscription ID']
        cust_id = row['Customer ID']
        start_dt = pd.to_datetime(row['Start Date'])
        
        if pd.isna(row['End Date']):
            end_dt = max_date
        else:
            end_dt = pd.to_datetime(row['End Date'])
            
        norm_plan = str(row['Plan']).lower()
        if 'basic' in norm_plan:
            actual_fee = 49.00
        elif 'pro' in norm_plan:
            actual_fee = 199.00
        else:
            actual_fee = 999.00
            
        # Generate monthly invoices
        current_dt = start_dt
        while current_dt <= end_dt:
            invoice_date = current_dt
            tx_id = f"TX-{tx_id_counter}"
            tx_id_counter += 1
            
            amount = actual_fee
            
            # Inject transaction outlier (anomaly): 0.5% chance of anomalous negative billing or extreme amount
            if np.random.rand() < 0.005:
                amount = np.random.choice([-150.00, 5000.00, -49.00])
                
            tx_data.append([
                tx_id, sub_id, invoice_date.strftime('%Y-%m-%d'), amount, 'Paid' if amount >= 0 else 'Refunded'
            ])
            
            # Increment month
            current_dt = current_dt + pd.DateOffset(months=1)
            
    tx_df = pd.DataFrame(tx_data, columns=[
        'Transaction ID', 'Subscription ID', 'Transaction Date', 'Amount', 'Payment Status'
    ])
    
    # Inject Duplicate Transaction records (e.g. duplicate webhook trigger for ~10 transactions)
    dup_tx = tx_df.sample(n=10, random_state=88).copy()
    tx_df = pd.concat([tx_df, dup_tx], ignore_index=True)
    
    tx_df.to_csv("Dataset/Raw/transactions.csv", index=False)
    print("Raw Transactions table created with anomalies.")
    print("Data generation complete!")

if __name__ == "__main__":
    download_public_dataset()
    create_relational_schema()
