import os
import pandas as pd
import numpy as np

# Paths
RAW_CUST_PATH = "Dataset/Raw/customers.csv"
RAW_SUB_PATH = "Dataset/Raw/subscriptions.csv"
RAW_TX_PATH = "Dataset/Raw/transactions.csv"

CLEANED_CUST_PATH = "Dataset/Cleaned/customers.csv"
CLEANED_SUB_PATH = "Dataset/Cleaned/subscriptions.csv"
CLEANED_TX_PATH = "Dataset/Cleaned/transactions.csv"

def clean_customers():
    """Cleans the customers dimension table."""
    print("Cleaning customers data...")
    df = pd.read_csv(RAW_CUST_PATH)
    initial_count = len(df)
    
    # 1. Deduplication based on Customer ID (keep the first record)
    df = df.drop_duplicates(subset=['Customer ID'], keep='first')
    dedup_count = len(df)
    print(f"  - Removed {initial_count - dedup_count} duplicate customer rows.")
    
    # 2. Standardize Region values mapping
    region_mapping = {
        'north america': 'North America',
        'na': 'North America',
        'north america ': 'North America',
        'n. america': 'North America',
        'europe': 'Europe',
        'eu': 'Europe',
        'asia-pacific': 'Asia-Pacific',
        'apac': 'Asia-Pacific',
        'asia pacific': 'Asia-Pacific',
        'latin america': 'Latin America',
        'latam': 'Latin America'
    }
    
    # Clean casing/whitespace safely
    def standardize_region_val(r):
        if pd.isna(r) or str(r).lower() in ['nan', 'none', '']:
            return np.nan
        r_str = str(r).strip().lower()
        if r_str in region_mapping:
            return region_mapping[r_str]
        return r_str.title()
        
    df['Region'] = df['Region'].apply(standardize_region_val)
    
    # 3. Impute missing Region values based on Country
    country_to_region = {
        'United States': 'North America',
        'Canada': 'North America',
        'United Kingdom': 'Europe',
        'France': 'Europe',
        'Germany': 'Europe',
        'Australia': 'Asia-Pacific',
        'Japan': 'Asia-Pacific',
        'India': 'Asia-Pacific',
        'Brazil': 'Latin America',
        'Mexico': 'Latin America'
    }
    
    # Find records where Region is null
    missing_region_mask = df['Region'].isna()
    for idx, row in df[missing_region_mask].iterrows():
        country = row['Country']
        inferred_region = country_to_region.get(country, 'Unknown')
        df.at[idx, 'Region'] = inferred_region
        
    print(f"  - Imputed missing regions based on country mapping.")
    
    # 4. Handle missing emails (impute using contact name)
    missing_email_mask = df['Email'].isna()
    for idx, row in df[missing_email_mask].iterrows():
        name = row['Contact Name']
        if pd.notna(name):
            clean_name = str(name).lower().replace(' ', '.')
            df.at[idx, 'Email'] = f"{clean_name}@example.com"
        else:
            df.at[idx, 'Email'] = "unknown.user@example.com"
            
    print(f"  - Imputed {missing_email_mask.sum()} missing customer emails.")
    
    # Standardize column types
    df['Region'] = df['Region'].fillna('Unknown')
    
    # Save cleaned customers
    df.to_csv(CLEANED_CUST_PATH, index=False)
    print(f"Cleaned Customers saved. Final shape: {df.shape}")
    return df

def clean_subscriptions():
    """Cleans the subscriptions dimension table."""
    print("Cleaning subscriptions data...")
    df = pd.read_csv(RAW_SUB_PATH)
    
    # 1. Standardize plan names
    plan_mapping = {
        'basic': 'Basic',
        'basic ': 'Basic',
        'pro': 'Professional',
        'professional': 'Professional',
        'enterprise': 'Enterprise'
    }
    df['Plan'] = df['Plan'].astype(str).str.strip().str.lower()
    df['Plan'] = df['Plan'].map(lambda p: plan_mapping.get(p, p.title()))
    
    # 2. Re-calculate correct fees if plan was corrected
    fee_mapping = {
        'Basic': 49.00,
        'Professional': 199.00,
        'Enterprise': 999.00
    }
    df['Monthly Fee'] = df['Plan'].map(fee_mapping)
    
    # 3. Clean Dates
    df['Start Date'] = pd.to_datetime(df['Start Date']).dt.strftime('%Y-%m-%d')
    df['End Date'] = pd.to_datetime(df['End Date']).dt.strftime('%Y-%m-%d')
    
    # Save cleaned subscriptions
    df.to_csv(CLEANED_SUB_PATH, index=False)
    print(f"Cleaned Subscriptions saved. Final shape: {df.shape}")
    return df

def clean_transactions():
    """Cleans the transactions fact table."""
    print("Cleaning transactions data...")
    df = pd.read_csv(RAW_TX_PATH)
    initial_count = len(df)
    
    # 1. Deduplicate based on Transaction ID
    df = df.drop_duplicates(subset=['Transaction ID'], keep='first')
    dedup_count = len(df)
    print(f"  - Removed {initial_count - dedup_count} duplicate transaction records.")
    
    # Load cleaned subscriptions to match theoretical fees
    subs_df = pd.read_csv(CLEANED_SUB_PATH)
    sub_fees = dict(zip(subs_df['Subscription ID'], subs_df['Monthly Fee']))
    
    # 2. Treat transaction outliers / anomalous amounts
    outlier_count = 0
    for idx, row in df.iterrows():
        sub_id = row['Subscription ID']
        actual_amount = row['Amount']
        theoretical_fee = sub_fees.get(sub_id, 0.0)
        
        # If amount is negative (refund/anomaly) or differs significantly from expected plan fee
        if actual_amount <= 0 or abs(actual_amount - theoretical_fee) > 1.0:
            df.at[idx, 'Amount'] = theoretical_fee
            df.at[idx, 'Payment Status'] = 'Paid'
            outlier_count += 1
            
    print(f"  - Cleaned and corrected {outlier_count} anomalous transaction amounts to match plan rates.")
    
    # 3. Clean Dates
    df['Transaction Date'] = pd.to_datetime(df['Transaction Date']).dt.strftime('%Y-%m-%d')
    
    # Save cleaned transactions
    df.to_csv(CLEANED_TX_PATH, index=False)
    print(f"Cleaned Transactions saved. Final shape: {df.shape}")
    return df

def main():
    print("Starting SaaS Data Cleaning Pipeline...")
    clean_customers()
    clean_subscriptions()
    clean_transactions()
    print("SaaS Data Cleaning Pipeline executed successfully!")

if __name__ == "__main__":
    main()
