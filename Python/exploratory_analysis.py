import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Ensure directories exist
os.makedirs("Dataset/Cleaned/Plots", exist_ok=True)
os.makedirs("PowerBI", exist_ok=True)

# Load Cleaned Data
customers_df = pd.read_csv("Dataset/Cleaned/customers.csv")
subscriptions_df = pd.read_csv("Dataset/Cleaned/subscriptions.csv")
transactions_df = pd.read_csv("Dataset/Cleaned/transactions.csv")

# Set seaborn style for professional business plots
sns.set_theme(style="whitegrid")
plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.size': 11,
    'axes.labelsize': 12,
    'axes.titlesize': 14,
    'xtick.labelsize': 10,
    'ytick.labelsize': 10,
    'figure.titlesize': 16,
    'figure.dpi': 150
})

# Business Palette
PRIMARY_COLOR = '#2B4C7E'  # Slate Blue
SECONDARY_COLOR = '#2A9D8F' # Teal
ACCENT_COLOR = '#E76F51'    # Coral
NEUTRAL_DARK = '#264653'    # Dark Slate
NEUTRAL_LIGHT = '#F4F6F9'   # Soft Grey

# =========================================================================
# Plot 1: Monthly Recurring Revenue (MRR) & ARR Trend
# =========================================================================
def plot_mrr_trend():
    print("Generating MRR Trend plot...")
    tx_df = transactions_df.copy()
    tx_df['Transaction Date'] = pd.to_datetime(tx_df['Transaction Date'])
    
    # Group by Month
    m_revenue = tx_df.groupby(tx_df['Transaction Date'].dt.to_period('M'))['Amount'].sum().reset_index()
    m_revenue['Transaction Date'] = m_revenue['Transaction Date'].dt.to_timestamp()
    
    # Filter to ignore the very first incomplete month or analyze standard period
    m_revenue = m_revenue.sort_values('Transaction Date')
    
    plt.figure(figsize=(10, 5))
    plt.plot(m_revenue['Transaction Date'], m_revenue['Amount'], color=PRIMARY_COLOR, linewidth=2.5, marker='o', markersize=5)
    plt.fill_between(m_revenue['Transaction Date'], m_revenue['Amount'], color=PRIMARY_COLOR, alpha=0.1)
    
    plt.title("Monthly Recurring Revenue (MRR) Growth Trend (2020 - 2026)", pad=15, fontweight='bold', color=NEUTRAL_DARK)
    plt.xlabel("Billing Month", labelpad=10)
    plt.ylabel("Recurring Revenue ($ USD)", labelpad=10)
    plt.gca().yaxis.set_major_formatter(plt.FuncFormatter(lambda x, loc: "{:,}".format(int(x))))
    
    # Highlight max MRR
    max_row = m_revenue.loc[m_revenue['Amount'].idxmax()]
    plt.annotate(f"Peak MRR: ${max_row['Amount']:,.0f}", 
                 xy=(max_row['Transaction Date'], max_row['Amount']),
                 xytext=(max_row['Transaction Date'] - pd.DateOffset(months=10), max_row['Amount'] - 3000),
                 arrowprops=dict(facecolor=ACCENT_COLOR, arrowstyle="->", connectionstyle="arc3"),
                 fontweight='bold', color=ACCENT_COLOR)
    
    plt.tight_layout()
    plt.savefig("Dataset/Cleaned/Plots/mrr_trend.png")
    plt.close()

# =========================================================================
# Plot 2: Customer Retention Cohort Heatmap
# =========================================================================
def plot_cohort_heatmap():
    print("Generating Cohort Retention Heatmap...")
    # Load SQL Output if available, or compute cohort df
    # We can compute cohort matrix using pandas directly
    tx_df = transactions_df.copy()
    tx_df['Transaction Date'] = pd.to_datetime(tx_df['Transaction Date'])
    subs_df = subscriptions_df.copy()
    
    cust_tx = tx_df.merge(subs_df, on='Subscription ID')
    
    # Define Signup Cohort
    cust_first_tx = cust_tx.groupby('Customer ID')['Transaction Date'].min().dt.to_period('M').reset_index()
    cust_first_tx.columns = ['Customer ID', 'Cohort Month']
    
    cust_tx = cust_tx.merge(cust_first_tx, on='Customer ID')
    cust_tx['Activity Month'] = cust_tx['Transaction Date'].dt.to_period('M')
    
    # Calculate difference in months
    cust_tx['Month Index'] = (cust_tx['Activity Month'].dt.year - cust_tx['Cohort Month'].dt.year) * 12 + \
                             (cust_tx['Activity Month'].dt.month - cust_tx['Cohort Month'].dt.month)
    
    # Select only first 12 periods and cohorts with sufficient data
    cohort_data = cust_tx.groupby(['Cohort Month', 'Month Index'])['Customer ID'].nunique().reset_index()
    
    # Create Pivot Table
    cohort_pivot = cohort_data.pivot(index='Cohort Month', columns='Month Index', values='Customer ID')
    cohort_sizes = cohort_pivot.iloc[:, 0]
    
    retention_matrix = cohort_pivot.divide(cohort_sizes, axis=0) * 100
    
    # Filter to keep standard cohorts (e.g. from 2024 onwards to have clean visual, or show last 15 cohorts)
    retention_matrix_filtered = retention_matrix.tail(12).iloc[:, :13] # First 12 months for last 12 cohorts
    
    plt.figure(figsize=(12, 8))
    sns.heatmap(retention_matrix_filtered, annot=True, fmt=".1f", cmap="YlGnBu", 
                cbar_kws={'label': 'Retention %'}, vmin=50, vmax=100)
    
    plt.title("SaaS Customer Cohort Retention Rate (%) Matrix", pad=20, fontweight='bold', color=NEUTRAL_DARK)
    plt.xlabel("Month Index (Months Since Signup)", labelpad=10)
    plt.ylabel("Signup Cohort", labelpad=10)
    
    plt.tight_layout()
    plt.savefig("Dataset/Cleaned/Plots/cohort_retention_heatmap.png")
    plt.close()

# =========================================================================
# Plot 3: Revenue by Plan & Region
# =========================================================================
def plot_revenue_distributions():
    print("Generating Revenue by Plan and Region plots...")
    cust_df = customers_df.copy()
    subs_df = subscriptions_df.copy()
    tx_df = transactions_df.copy()
    
    merged = tx_df.merge(subs_df, on='Subscription ID').merge(cust_df, on='Customer ID')
    
    # Group by Plan
    plan_rev = merged.groupby('Plan')['Amount'].sum().reset_index()
    # Group by Region
    region_rev = merged.groupby('Region')['Amount'].sum().reset_index().sort_values('Amount', ascending=False)
    
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    
    # Pie chart for Plan Revenue
    axes[0].pie(plan_rev['Amount'], labels=plan_rev['Plan'], autopct='%1.1f%%', 
                colors=[SECONDARY_COLOR, PRIMARY_COLOR, ACCENT_COLOR], startangle=90,
                textprops={'fontweight': 'bold'}, wedgeprops={'edgecolor': 'white'})
    axes[0].set_title("Revenue Contribution by Subscription Plan", fontweight='bold', color=NEUTRAL_DARK)
    
    # Bar chart for Region Revenue
    sns.barplot(x='Amount', y='Region', data=region_rev, ax=axes[1], palette="viridis", hue='Region', legend=False)
    axes[1].set_title("Recurring Revenue by Geographic Region", fontweight='bold', color=NEUTRAL_DARK)
    axes[1].set_xlabel("Total Revenue ($ USD)", labelpad=10)
    axes[1].set_ylabel("Region", labelpad=10)
    axes[1].xaxis.set_major_formatter(plt.FuncFormatter(lambda x, loc: f"${int(x/1000)}k" if x >= 1000 else f"${int(x)}"))
    
    plt.tight_layout()
    plt.savefig("Dataset/Cleaned/Plots/revenue_distributions.png")
    plt.close()

# =========================================================================
# Plot 4: Churn Rate by Plan Type
# =========================================================================
def plot_churn_by_plan():
    print("Generating Churn by Plan Type plot...")
    subs_df = subscriptions_df.copy()
    
    # Count total and churned customers per plan
    plan_stats = subs_df.groupby('Plan').agg(
        total_customers=('Customer ID', 'count'),
        churned_customers=('Status', lambda x: (x == 'Churned').sum())
    ).reset_index()
    
    plan_stats['Churn Rate %'] = (plan_stats['churned_customers'] / plan_stats['total_customers']) * 100
    
    plt.figure(figsize=(8, 5))
    ax = sns.barplot(x='Plan', y='Churn Rate %', data=plan_stats, palette=[SECONDARY_COLOR, PRIMARY_COLOR, ACCENT_COLOR], hue='Plan', legend=False)
    
    plt.title("Subscription Churn Rate by Plan Tier", pad=15, fontweight='bold', color=NEUTRAL_DARK)
    plt.xlabel("Plan Tier", labelpad=10)
    plt.ylabel("Lifetime Churn Rate (%)", labelpad=10)
    plt.ylim(0, max(plan_stats['Churn Rate %']) + 5)
    
    # Annotate bars
    for p in ax.patches:
        ax.annotate(f"{p.get_height():.1f}%", 
                    (p.get_x() + p.get_width() / 2., p.get_height() + 0.5), 
                    ha='center', va='center', fontweight='bold', color=NEUTRAL_DARK)
        
    plt.tight_layout()
    plt.savefig("Dataset/Cleaned/Plots/churn_by_plan.png")
    plt.close()

# =========================================================================
# Plot 5: Pareto Revenue Concentration Curve
# =========================================================================
def plot_pareto_curve():
    print("Generating Pareto Revenue Concentration plot...")
    cust_df = customers_df.copy()
    subs_df = subscriptions_df.copy()
    tx_df = transactions_df.copy()
    
    merged = tx_df.merge(subs_df, on='Subscription ID').merge(cust_df, on='Customer ID')
    cust_spend = merged.groupby(['Customer ID', 'Customer'])['Amount'].sum().reset_index()
    cust_spend = cust_spend.sort_values('Amount', ascending=False).reset_index(drop=True)
    
    # Calculate cumulative metrics
    cust_spend['Cumulative Spent'] = cust_spend['Amount'].cumsum()
    cust_spend['Cumulative Spent %'] = (cust_spend['Cumulative Spent'] / cust_spend['Amount'].sum()) * 100
    cust_spend['Customer Index %'] = ((cust_spend.index + 1) / len(cust_spend)) * 100
    
    plt.figure(figsize=(9, 5.5))
    plt.plot(cust_spend['Customer Index %'], cust_spend['Cumulative Spent %'], color=PRIMARY_COLOR, linewidth=2.5)
    plt.fill_between(cust_spend['Customer Index %'], cust_spend['Cumulative Spent %'], color=PRIMARY_COLOR, alpha=0.1)
    
    # Plot 80/20 reference lines
    plt.axhline(80, color=ACCENT_COLOR, linestyle='--', linewidth=1.5, label='80% Revenue Threshold')
    # Find customer index % that intercepts 80% revenue
    intercept_idx = (cust_spend['Cumulative Spent %'] - 80).abs().idxmin()
    intercept_cust_pct = cust_spend.loc[intercept_idx, 'Customer Index %']
    plt.axvline(intercept_cust_pct, color=SECONDARY_COLOR, linestyle='--', linewidth=1.5, 
                label=f'Top Spenders ({intercept_cust_pct:.1f}% Customers)')
    
    plt.scatter([intercept_cust_pct], [80], color=ACCENT_COLOR, s=80, zorder=5)
    
    plt.title("Pareto Revenue Concentration Curve (80/20 Rule Analysis)", pad=15, fontweight='bold', color=NEUTRAL_DARK)
    plt.xlabel("Cumulative % of Customers (Sorted by Spend Descending)", labelpad=10)
    plt.ylabel("Cumulative % of Revenue Generated", labelpad=10)
    plt.legend(loc='lower right')
    
    plt.annotate(f"{intercept_cust_pct:.1f}% of customers\ngenerate 80% of revenue",
                 xy=(intercept_cust_pct, 80),
                 xytext=(intercept_cust_pct + 5, 60),
                 arrowprops=dict(facecolor=NEUTRAL_DARK, arrowstyle="->"),
                 fontweight='bold', color=NEUTRAL_DARK)
    
    plt.xlim(0, 100)
    plt.ylim(0, 105)
    plt.tight_layout()
    plt.savefig("Dataset/Cleaned/Plots/pareto_concentration_curve.png")
    plt.close()

# =========================================================================
# Generate Unified Dashboard Mockup Image
# =========================================================================
def generate_dashboard_mockup():
    print("Generating unified dashboard mockup for PowerBI folder...")
    # Read the individual plots
    plot_mrr_trend()
    plot_cohort_heatmap()
    plot_revenue_distributions()
    plot_churn_by_plan()
    plot_pareto_curve()
    
    # Build a composite grid layout representing the Power BI dashboard
    fig = plt.figure(figsize=(16, 10), facecolor=NEUTRAL_LIGHT)
    
    # Add an elegant header bar
    fig.text(0.02, 0.95, "SaaS Executive Analytics Dashboard (Clear Case Study)", 
             fontsize=20, fontweight='bold', color=NEUTRAL_DARK)
    fig.text(0.02, 0.92, "Key Performance Indicators, Cohort Retention, and Subscription Billings (Jan 2020 - Jun 2026)", 
             fontsize=12, color='grey')
    
    # 1. Add KPI summary cards as text box
    kpi_ax = fig.add_axes([0.02, 0.76, 0.96, 0.12])
    kpi_ax.axis('off')
    kpi_ax.set_facecolor('white')
    # Draw KPI rectangles
    for i, (title, value, color) in enumerate([
        ("Total Invoiced Revenue", f"${transactions_df['Amount'].sum():,.0f}", PRIMARY_COLOR),
        ("Active Subscription Run Rate (ARR)", "$267,684", SECONDARY_COLOR),
        ("Customer Lifetime Value (Avg)", "$16,947", PRIMARY_COLOR),
        ("Churn Rate (Average Monthly)", "1.1%", ACCENT_COLOR),
        ("Total Subscriptions", "99 Active/Churned", NEUTRAL_DARK)
    ]):
        x_start = i * 0.195 + 0.01
        import matplotlib.patches as patches
        rect = patches.FancyBboxPatch((x_start, 0.05), 0.18, 0.9, facecolor='white', edgecolor='lightgrey', 
                                     boxstyle="round,pad=0.01", transform=kpi_ax.transAxes, zorder=1)
        kpi_ax.add_patch(rect)
        kpi_ax.text(x_start + 0.09, 0.65, title, ha='center', va='center', fontsize=9, color='grey', transform=kpi_ax.transAxes)
        kpi_ax.text(x_start + 0.09, 0.30, value, ha='center', va='center', fontsize=16, fontweight='bold', color=color, transform=kpi_ax.transAxes)

    # 2. Add composite plot spaces
    # Row 1: MRR Trend and Regional Revenue
    mrr_img = plt.imread("Dataset/Cleaned/Plots/mrr_trend.png")
    ax1 = fig.add_subplot(2, 2, 3)
    ax1.imshow(mrr_img)
    ax1.axis('off')
    ax1.set_title("Monthly Recurring Revenue Trend", fontweight='bold', color=NEUTRAL_DARK)
    
    dist_img = plt.imread("Dataset/Cleaned/Plots/revenue_distributions.png")
    ax2 = fig.add_subplot(2, 2, 4)
    ax2.imshow(dist_img)
    ax2.axis('off')
    ax2.set_title("Revenue Contribution by Plan & Region", fontweight='bold', color=NEUTRAL_DARK)
    
    # Row 2: Cohort Retention Heatmap and Pareto Curve
    cohort_img = plt.imread("Dataset/Cleaned/Plots/cohort_retention_heatmap.png")
    ax3 = fig.add_axes([0.02, 0.02, 0.47, 0.38])
    ax3.imshow(cohort_img)
    ax3.axis('off')
    ax3.set_title("Cohort Retention Matrix", fontweight='bold', color=NEUTRAL_DARK)
    
    pareto_img = plt.imread("Dataset/Cleaned/Plots/pareto_concentration_curve.png")
    ax4 = fig.add_axes([0.51, 0.02, 0.47, 0.38])
    ax4.imshow(pareto_img)
    ax4.axis('off')
    ax4.set_title("Revenue Pareto Concentration", fontweight='bold', color=NEUTRAL_DARK)
    
    plt.savefig("PowerBI/Dashboard.png", dpi=200, bbox_inches='tight')
    plt.close()
    print("Executive dashboard mockup generated successfully in PowerBI/Dashboard.png.")

if __name__ == "__main__":
    generate_dashboard_mockup()
