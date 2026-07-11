import os
import pandas as pd
import numpy as np

# Load Cleaned Data
customers_df = pd.read_csv("Dataset/Cleaned/customers.csv")
subscriptions_df = pd.read_csv("Dataset/Cleaned/subscriptions.csv")
transactions_df = pd.read_csv("Dataset/Cleaned/transactions.csv")

def calculate_kpis():
    print("Calculating SaaS Customer Retention & Subscription KPIs...")
    
    # 1. Customer Counts
    total_customers = customers_df['Customer ID'].nunique()
    active_customers = subscriptions_df[subscriptions_df['Status'] == 'Active']['Customer ID'].nunique()
    churned_customers = subscriptions_df[subscriptions_df['Status'] == 'Churned']['Customer ID'].nunique()
    
    # Churn metrics
    lifetime_churn_rate = (churned_customers / total_customers) * 100
    
    # 2. Monthly Recurring Revenue (MRR) as of the final full month (June 2026)
    transactions_df['Transaction Date'] = pd.to_datetime(transactions_df['Transaction Date'])
    final_month_date = transactions_df['Transaction Date'].max()
    final_month_str = final_month_date.strftime('%Y-%m')
    
    # Standard billing run in the final month
    final_month_tx = transactions_df[transactions_df['Transaction Date'].dt.to_period('M') == final_month_str]
    final_mrr = final_month_tx['Amount'].sum()
    final_arr = final_mrr * 12
    
    # 3. Average Revenue Per User (ARPU) - Monthly average per paying customer
    paying_custs_final_month = final_month_tx['Subscription ID'].nunique()
    arpu = final_mrr / paying_custs_final_month if paying_custs_final_month > 0 else 0
    
    # 4. Customer Lifetime Value (CLV) - Cumulative revenue per customer
    cust_spend = transactions_df.merge(subscriptions_df, on='Subscription ID')
    cust_totals = cust_spend.groupby('Customer ID')['Amount'].sum()
    avg_cumulative_clv = cust_totals.mean()
    
    # 5. Segment-wise Average CLV and tenure
    segment_data = transactions_df.merge(subscriptions_df, on='Subscription ID').merge(customers_df, on='Customer ID')
    segment_kpis = segment_data.groupby('Segment').agg(
        total_customers=('Customer ID', 'nunique'),
        total_revenue=('Amount', 'sum'),
        avg_payment_count=('Transaction ID', lambda x: len(x) / x.nunique()) # approx payments per customer
    ).reset_index()
    
    segment_kpis['ARPU'] = segment_kpis['total_revenue'] / segment_kpis['total_customers']
    
    # 6. Average subscription tenure (months) for churned customers
    churned_subs = subscriptions_df[subscriptions_df['Status'] == 'Churned'].copy()
    churned_subs['Start Date'] = pd.to_datetime(churned_subs['Start Date'])
    churned_subs['End Date'] = pd.to_datetime(churned_subs['End Date'])
    churned_subs['Tenure Months'] = (churned_subs['End Date'].dt.year - churned_subs['Start Date'].dt.year) * 12 + \
                                    (churned_subs['End Date'].dt.month - churned_subs['Start Date'].dt.month)
    avg_churn_tenure = churned_subs['Tenure Months'].mean()
    
    # 7. Pareto Analysis Summary
    sorted_spenders = cust_totals.sort_values(ascending=False)
    top_20_count = int(np.ceil(0.20 * len(sorted_spenders)))
    top_20_revenue = sorted_spenders.iloc[:top_20_count].sum()
    total_company_revenue = sorted_spenders.sum()
    pareto_share_pct = (top_20_revenue / total_company_revenue) * 100
    
    # 8. Subscription distribution
    plan_counts = subscriptions_df['Plan'].value_counts()
    plan_revenue = segment_data.groupby('Plan')['Amount'].sum()
    
    # 9. Regional distribution
    region_revenue = segment_data.groupby('Region')['Amount'].sum().sort_values(ascending=False)
    region_revenue_pct = (region_revenue / total_company_revenue) * 100
    
    # Compile output text
    summary = []
    summary.append("="*80)
    summary.append("CUSTOMER RETENTION & SUBSCRIPTION ANALYTICS - KEY PERFORMANCE INDICATORS (KPIs)")
    summary.append("="*80)
    summary.append(f"Core Financial Metrics (As of Final Billing Cycle: {final_month_str}):")
    summary.append(f"  - Monthly Recurring Revenue (MRR):  ${final_mrr:,.2f}")
    summary.append(f"  - Annual Recurring Revenue (ARR):   ${final_arr:,.2f}")
    summary.append(f"  - Average Revenue Per User (ARPU):  ${arpu:,.2f} / month")
    summary.append(f"  - Cumulative Revenue (All Time):   ${total_company_revenue:,.2f}")
    summary.append("")
    summary.append(f"Customer Retention Metrics:")
    summary.append(f"  - Total Customers (All Time):        {total_customers}")
    summary.append(f"  - Active Customers:                 {active_customers} ({active_customers/total_customers*100:.1f}%)")
    summary.append(f"  - Churned Customers:                {churned_customers} ({lifetime_churn_rate:.1f}%)")
    summary.append(f"  - Avg Tenure of Churned Users:       {avg_churn_tenure:.1f} months")
    summary.append(f"  - Cumulative Customer Lifetime Value (CLV - Avg): ${avg_cumulative_clv:,.2f}")
    summary.append("")
    summary.append(f"Pareto 80/20 Revenue Concentration Risk:")
    summary.append(f"  - Top 20% of Spenders (n={top_20_count}): generated {pareto_share_pct:.2f}% of total revenue (${top_20_revenue:,.2f})")
    summary.append("")
    summary.append(f"Customer Segment Deep-Dive (Cumulative metrics):")
    for idx, r in segment_kpis.iterrows():
        summary.append(f"  - {r['Segment']}: {r['total_customers']} customers | Total Rev: ${r['total_revenue']:,.2f} | Avg CLV: ${r['ARPU']:,.2f}")
    summary.append("")
    summary.append(f"Subscription Plan Distribution:")
    for plan, count in plan_counts.items():
        rev = plan_revenue.get(plan, 0)
        summary.append(f"  - {plan}: {count} subscriptions ({count/total_customers*100:.1f}%) | Cumulative Revenue: ${rev:,.2f} ({rev/total_company_revenue*100:.1f}%)")
    summary.append("")
    summary.append(f"Geographic Revenue Distribution:")
    for region, rev in region_revenue.items():
        pct = region_revenue_pct.get(region, 0)
        summary.append(f"  - {region}: ${rev:,.2f} ({pct:.1f}%)")
    summary.append("="*80)
    
    output_text = "\n".join(summary)
    print(output_text)
    
    # Save to file
    with open("Dataset/Cleaned/kpi_summary.txt", "w") as f:
        f.write(output_text)
    print("KPI summary report saved to Dataset/Cleaned/kpi_summary.txt")

if __name__ == "__main__":
    calculate_kpis()
