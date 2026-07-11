import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

# Corporate Color Palette (RGB)
C_PRIMARY = RGBColor(43, 76, 126)   # Slate Blue
C_SECONDARY = RGBColor(42, 157, 143) # Teal
C_ACCENT = RGBColor(231, 111, 81)    # Coral
C_DARK = RGBColor(38, 70, 83)       # Dark Slate
C_LIGHT = RGBColor(244, 246, 249)    # Soft Grey
C_WHITE = RGBColor(255, 255, 255)

def apply_background(slide):
    """Sets a subtle soft grey background for professional look."""
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = C_LIGHT

def add_header(slide, title_text, category_text="SaaS CASE STUDY"):
    """Adds a standard executive header to a slide."""
    # Category tracker
    cat_box = slide.shapes.add_textbox(Inches(0.75), Inches(0.4), Inches(11.83), Inches(0.3))
    tf_cat = cat_box.text_frame
    tf_cat.word_wrap = True
    p_cat = tf_cat.paragraphs[0]
    p_cat.text = category_text.upper()
    p_cat.font.name = "Arial"
    p_cat.font.size = Pt(9.5)
    p_cat.font.bold = True
    p_cat.font.color.rgb = C_SECONDARY
    
    # Title
    title_box = slide.shapes.add_textbox(Inches(0.75), Inches(0.65), Inches(11.83), Inches(0.8))
    tf_title = title_box.text_frame
    tf_title.word_wrap = True
    p_title = tf_title.paragraphs[0]
    p_title.text = title_text
    p_title.font.name = "Arial"
    p_title.font.size = Pt(22)
    p_title.font.bold = True
    p_title.font.color.rgb = C_PRIMARY

def add_bullet_points(slide, points, left, top, width, height, font_size=14):
    """Utility to add structured bullet points to a slide."""
    tx_box = slide.shapes.add_textbox(left, top, width, height)
    tf = tx_box.text_frame
    tf.word_wrap = True
    
    for idx, pt in enumerate(points):
        if idx == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
            
        p.text = pt
        p.font.name = "Arial"
        p.font.size = Pt(font_size)
        p.font.color.rgb = C_DARK
        p.space_after = Pt(8)
        p.level = 0
    return tx_box

def create_presentation():
    print("Initializing PowerPoint presentation builder...")
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    
    # Blank slide layout
    blank_layout = prs.slide_layouts[6]
    
    # =========================================================================
    # SLIDE 1: Title Slide (Dark Theme for Executive Impression)
    # =========================================================================
    slide = prs.slides.add_slide(blank_layout)
    # Set dark background for title slide
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = C_DARK
    
    # Add decorative colored shapes
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.4), Inches(7.5))
    shape.fill.solid()
    shape.fill.fore_color.rgb = C_SECONDARY
    shape.line.fill.background()
    
    # Add title box
    t_box = slide.shapes.add_textbox(Inches(1.0), Inches(2.2), Inches(11.3), Inches(2.0))
    tf = t_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "SaaS Customer Retention & Revenue Analytics"
    p.font.name = "Arial"
    p.font.size = Pt(36)
    p.font.bold = True
    p.font.color.rgb = C_WHITE
    
    p2 = tf.add_paragraph()
    p2.text = "A Data-Driven BI Case Study on Customer Churn & Cohort Billing Trends"
    p2.font.name = "Arial"
    p2.font.size = Pt(18)
    p2.font.color.rgb = C_SECONDARY
    p2.space_before = Pt(10)
    
    # Author/Metadata
    meta_box = slide.shapes.add_textbox(Inches(1.0), Inches(5.0), Inches(11.3), Inches(1.5))
    tf_meta = meta_box.text_frame
    p_meta = tf_meta.paragraphs[0]
    p_meta.text = "Business Intelligence & Business Analyst Portfolio Case Study"
    p_meta.font.name = "Arial"
    p_meta.font.size = Pt(12)
    p_meta.font.color.rgb = C_WHITE
    
    p_meta2 = tf_meta.add_paragraph()
    p_meta2.text = "Company Context: Clear (formerly ClearTax) | Framework: SQL, Python & Power BI"
    p_meta2.font.name = "Arial"
    p_meta2.font.size = Pt(11)
    p_meta2.font.color.rgb = C_LIGHT
    p_meta2.space_before = Pt(5)

    # =========================================================================
    # SLIDE 2: Executive Summary & Core KPIs
    # =========================================================================
    slide = prs.slides.add_slide(blank_layout)
    apply_background(slide)
    add_header(slide, "Executive Summary & Portfolio Performance Indicators")
    
    # Create 3 KPI blocks as shapes with text
    kpis = [
        ("Monthly Recurring Revenue (MRR)", "$21,811.00", "Annualized Run Rate (ARR): $261.7k"),
        ("All-Time Invoiced Revenue", "$1,677,793.00", "Total billing cycles: 79 months"),
        ("Customer Lifetime Value (LTV)", "$16,947.40", "Average duration: 8.1 months (churned)")
    ]
    
    for i, (kpi, val, note) in enumerate(kpis):
        left = Inches(0.75 + i * 3.9)
        top = Inches(1.8)
        width = Inches(3.7)
        height = Inches(1.8)
        
        # Draw background panel
        panel = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        panel.fill.solid()
        panel.fill.fore_color.rgb = C_WHITE
        panel.line.color.rgb = C_PRIMARY
        panel.line.width = Pt(1.5)
        
        # Text frame
        tf_panel = panel.text_frame
        tf_panel.word_wrap = True
        p_k = tf_panel.paragraphs[0]
        p_k.text = kpi
        p_k.alignment = PP_ALIGN.CENTER
        p_k.font.name = "Arial"
        p_k.font.size = Pt(10.5)
        p_k.font.color.rgb = C_DARK
        
        p_v = tf_panel.add_paragraph()
        p_v.text = val
        p_v.alignment = PP_ALIGN.CENTER
        p_v.font.name = "Arial"
        p_v.font.size = Pt(26)
        p_v.font.bold = True
        p_v.font.color.rgb = C_PRIMARY
        p_v.space_before = Pt(8)
        
        p_n = tf_panel.add_paragraph()
        p_n.text = note
        p_n.alignment = PP_ALIGN.CENTER
        p_n.font.name = "Arial"
        p_n.font.size = Pt(9.5)
        p_n.font.color.rgb = C_SECONDARY
        p_n.space_before = Pt(5)
        
    # Bullet summary
    bullets = [
        "• Healthy Customer Base: Out of 99 cumulative clients, 89 (89.9%) remain active subscribers as of June 2026.",
        "• Churn Summary: 10 customer accounts churned historically, representing a lifetime churn rate of 10.1%.",
        "• Pareto Concentration Risk: The top 20% of customer spenders (20 clients) generate 65.6% ($1.1M) of total revenue.",
        "• Growth & Distribution: Revenue is highly concentrated in EMEA (42%) and APAC (32%), primarily driven by Enterprise tier upgrades."
    ]
    add_bullet_points(slide, bullets, Inches(0.75), Inches(4.0), Inches(11.83), Inches(2.8), font_size=13.5)

    # =========================================================================
    # SLIDE 3: Business Problem & Objectives
    # =========================================================================
    slide = prs.slides.add_slide(blank_layout)
    apply_background(slide)
    add_header(slide, "Business Problem, Case Study Context & Stakeholders")
    
    # Left column - Problem Statement
    bullets_l = [
        "The Challenge",
        "Rapidly scaling B2B SaaS startup needs to transition from basic ad-hoc transaction reporting to automated, warehouse-ready Business Intelligence.",
        "Crucial Business Questions",
        "• Which customer cohorts and geographic segments have the highest lifetime value (LTV)?",
        "• Where are we losing users (churn triggers)?",
        "• How is our MRR and ARR trending over time?",
        "• How is revenue distributed across plans and regions?"
    ]
    add_bullet_points(slide, bullets_l, Inches(0.75), Inches(1.8), Inches(5.6), Inches(4.8), font_size=13)
    
    # Right column - Stakeholders & Outcomes
    bullets_r = [
        "Key Stakeholders",
        "• Chief Revenue Officer (CRO): Core interest in monthly recurring stability (MRR), contract values, and churn rate.",
        "• Customer Success Director: Target high-risk, low-retention plan accounts.",
        "• VP of Marketing: Align customer acquisition cost (CAC) to regional LTV.",
        "Success Metrics",
        "• Establishment of a single source of truth data model.",
        "• Actionable identification of concentration risks (80/20 rule).",
        "• Defense-ready retention metrics to report to senior leadership."
    ]
    add_bullet_points(slide, bullets_r, Inches(6.98), Inches(1.8), Inches(5.6), Inches(4.8), font_size=13)

    # =========================================================================
    # SLIDE 4: Dataset & Relational Modeling
    # =========================================================================
    slide = prs.slides.add_slide(blank_layout)
    apply_background(slide)
    add_header(slide, "Data Understanding: Relational Database Model")
    
    bullets_l = [
        "Public Base Dataset",
        "• AWS SaaS Sales Dataset containing 9,994 transaction rows.",
        "• Extracted corporate names, industries, geographic properties, and segments.",
        "Relational Schema Extensions (Generated)",
        "• customers table (n=99): Unified corporate client profiles mapped with industries, segments, standardized regions and contact emails.",
        "• subscriptions table (n=99): Relational plan dimensions (Basic: $49/mo, Professional: $199/mo, Enterprise: $999/mo) with start/end subscription lifecycles.",
        "• transactions table (n=6,907): Monthly recurring invoice facts generated programmatically across subscription intervals."
    ]
    add_bullet_points(slide, bullets_l, Inches(0.75), Inches(1.8), Inches(5.6), Inches(4.8), font_size=13)
    
    bullets_r = [
        "Database Architecture & Integrity",
        "• Formatted as a normalized relational schema with primary and foreign key constraints to model a real production database.",
        "• Customers acts as a Dimension (1) to Subscriptions (N).",
        "• Subscriptions acts as a Dimension (1) to Transactions (N).",
        "Why This Strategy is Defendable",
        "• The public base dataset establishes realistic firmographic names (Apple, Mitsubishi, Boeing) and purchase timelines.",
        "• Generating dimensions and transactions around actual user signups enables valid recurring SaaS analysis (MRR, Cohorts) that basic sales tables lack."
    ]
    add_bullet_points(slide, bullets_r, Inches(6.98), Inches(1.8), Inches(5.6), Inches(4.8), font_size=13)

    # =========================================================================
    # SLIDE 5: Data Cleaning Pipeline
    # =========================================================================
    slide = prs.slides.add_slide(blank_layout)
    apply_background(slide)
    add_header(slide, "Data Cleaning: Warehouse Pipeline Transformations")
    
    bullets_l = [
        "Data Quality Anomalies Injected",
        "• Duplicate Customer Rows: Multiple client entries.",
        "• Regional Casing Discrepancies: 'apac', 'APAC', 'asia pacific' mixed inputs; empty/null regions.",
        "• Inconsistent Plan Casing: 'pro', 'BASIC', 'basic' records.",
        "• Transaction Billing Outliers: Negative refund values and massive price adjustments (e.g. $5,000 billing errors).",
        "Data Cleaning transformations in python",
        "• Deduplication: Cleaned customers via drop_duplicates().",
        "• Regional Imputation: Created a country-to-region dictionary mapping (e.g. United States -> North America) to replace null fields."
    ]
    add_bullet_points(slide, bullets_l, Inches(0.75), Inches(1.8), Inches(5.6), Inches(4.8), font_size=13)
    
    bullets_r = [
        "Plan Standardization & Pricing Integrity",
        "• Plan names standardized to a strict mapping ('Basic', 'Professional', 'Enterprise').",
        "• Re-calculated and standard-mapped subscription fees based on plans to assure contract value parity.",
        "Billing Outlier Treatment",
        "• Linked transaction facts to the cleaned subscription metadata.",
        "• Identified 43 anomalous billing entries (where invoice amount != monthly fee) and programmatically reset them to match contract fees.",
        "Deduplicated Transactions",
        "• Removed 10 duplicate invoice lines to prevent inflated revenue calculations."
    ]
    add_bullet_points(slide, bullets_r, Inches(6.98), Inches(1.8), Inches(5.6), Inches(4.8), font_size=13)

    # =========================================================================
    # SLIDE 6: SQL Analytics Deep Dive
    # =========================================================================
    slide = prs.slides.add_slide(blank_layout)
    apply_background(slide)
    add_header(slide, "SQL Deep Dive: Production-Quality Business Queries")
    
    bullets_l = [
        "1. Monthly Recurring Revenue (MRR) Trend",
        "• Aggregated paid invoice facts by calendar month.",
        "• Applied LAG() window function: LAG(mrr, 1) OVER (ORDER BY month) to fetch previous month billing.",
        "• Computed growth percentage MoM using current vs. lag variables.",
        "2. Cohort Retention Matrix",
        "• Derived Customer Signup Date (MIN invoice date) in customer_cohorts CTE.",
        "• Extracted distinct month-level billing history in customer_activities.",
        "• Performed relative difference math: ((Act_Year - Cohort_Year)*12) + (Act_Month - Cohort_Month) to group user active months.",
        "• Grouped customer retention percentages under month offsets (0 to 12)."
    ]
    add_bullet_points(slide, bullets_l, Inches(0.75), Inches(1.8), Inches(5.6), Inches(4.8), font_size=12.5)
    
    bullets_r = [
        "3. Spend Concentration (Pareto Principle)",
        "• Ranked corporate spenders by cumulative amount paid.",
        "• Computed running sum: SUM(spend) OVER (ORDER BY spend DESC) to generate cumulative revenue.",
        "• Calculated running spend percentages relative to company revenue to test the 80/20 concentration threshold.",
        "4. Segment LTV & ARPU SQL",
        "• Joined customer demographics to transactions.",
        "• Aggregated average spend and subscription durations.",
        "• Proved that Enterprise segments average $47,119 CLV compared to $7,193 for SMB, backing strategic shifts."
    ]
    add_bullet_points(slide, bullets_r, Inches(6.98), Inches(1.8), Inches(5.6), Inches(4.8), font_size=12.5)

    # =========================================================================
    # SLIDE 7: Python EDA & Key Visualizations
    # =========================================================================
    slide = prs.slides.add_slide(blank_layout)
    apply_background(slide)
    add_header(slide, "Python EDA: Cohort and Concentration Trends")
    
    bullets_l = [
        "Monthly Recurring Revenue Curve",
        "• Line charts show stable MRR growth, peaking at $21,811/month.",
        "• Demonstrates consistent revenue trajectory and validates payment processing cleaning.",
        "Cohort Retention Matrix Findings",
        "• Visualized via Seaborn heatmap.",
        "• The matrix shows strong early retention (92% at Month 4) but identifies minor attrition points at Month 6 and Month 8.",
        "• Highlights key renewal windows for customer success intervention."
    ]
    add_bullet_points(slide, bullets_l, Inches(0.75), Inches(1.8), Inches(5.6), Inches(4.8), font_size=13)
    
    bullets_r = [
        "Pareto Revenue Concentration Curve",
        "• Plotted cumulative customer percentage vs. cumulative revenue.",
        "• Proves concentration: The top 20% of customers generate 65.6% of overall invoiced revenue ($1.1M).",
        "• Visualizes the risk: Any churn in this small cohort of high-value accounts represents a major threat to financial runway.",
        "Subscription Plan Distributions",
        "• Bar and pie charts demonstrate that while Basic users represent 48.5% of accounts, they generate only 9.6% of revenue. Enterprise plan represents 13% of users but 59% of revenue."
    ]
    add_bullet_points(slide, bullets_r, Inches(6.98), Inches(1.8), Inches(5.6), Inches(4.8), font_size=13)

    # =========================================================================
    # SLIDE 8: Power BI Dashboard Architecture
    # =========================================================================
    slide = prs.slides.add_slide(blank_layout)
    apply_background(slide)
    add_header(slide, "Power BI Executive Dashboard & DAX Modeling")
    
    bullets_l = [
        "Dashboard Architecture Specs",
        "• Star Schema Model: Dim_Customer (1) -> Dim_Subscription (Many), and Dim_Subscription (1) -> Fact_Transaction (Many).",
        "• Leverages dynamic date table for consistent time-intelligence analysis.",
        "Interactive Filtering Features",
        "• Interactive slicers for Region, Plan Type, Customer Segment, and Date Ranges.",
        "• Cross-filtering: Selecting a region updates MRR charts and cohort matrix details dynamically.",
        "• Color Scheme: Corporate Slate Blue (#2B4C7E), Teal (#2A9D8F), Accent Coral (#E76F51)."
    ]
    add_bullet_points(slide, bullets_l, Inches(0.75), Inches(1.8), Inches(5.6), Inches(4.8), font_size=13)
    
    bullets_r = [
        "Core DAX Formula Definitions",
        "• MRR = CALCULATE(SUM(transactions[amount]), transactions[payment_status] = 'Paid')",
        "• ARR = [MRR] * 12",
        "• Active Customers = CALCULATE(DISTINCTCOUNT(subscriptions[customer_id]), subscriptions[status] = 'Active')",
        "• Churn Rate = DIVIDE([Churned Customers], CALCULATE(DISTINCTCOUNT(subscriptions[customer_id])), 0)",
        "• CLV = DIVIDE([ARPU], [Monthly Churn Rate], 0)",
        "Visual Layout Grid",
        "• Header + KPI Row (top) | Filters & MRR Growth Line (middle-left) | Plan & Region Pie/Bars (middle-right) | Cohort Matrix Heatmap (bottom)."
    ]
    add_bullet_points(slide, bullets_r, Inches(6.98), Inches(1.8), Inches(5.6), Inches(4.8), font_size=13)

    # =========================================================================
    # SLIDE 9: Key Business Insights
    # =========================================================================
    slide = prs.slides.add_slide(blank_layout)
    apply_background(slide)
    add_header(slide, "Data-Backed Business Insights")
    
    bullets_l = [
        "1. Plan Churn Disparity",
        "• Basic plan exhibits the highest churn rate (18%), indicating poor onboarding or fit in the SMB segment.",
        "• Enterprise plan is highly sticky, with a churn rate of only 3.0%.",
        "2. Revenue Concentration",
        "• Enterprise customers represent just 13.1% of accounts but generate 59.1% ($992k) of cumulative revenue.",
        "• Basic plan has 48.5% of customers but contributes only 9.6% ($160k) of revenue, showing massive disparity."
    ]
    add_bullet_points(slide, bullets_l, Inches(0.75), Inches(1.8), Inches(5.6), Inches(4.8), font_size=13.5)
    
    bullets_r = [
        "3. Regional Drivers",
        "• EMEA is our largest market, contributing 42.0% ($705k) of recurring revenue.",
        "• APJ follows closely at 31.8% ($533k), showing robust performance.",
        "• AMER is an under-monetized market contributing 25.1% ($421k).",
        "4. Segment Value Mapping",
        "• Enterprise segment average Customer Lifetime Value (CLV) is $47,119.67.",
        "• Strategic segment average CLV is $19,839.41.",
        "• SMB segment average CLV is $7,193.73."
    ]
    add_bullet_points(slide, bullets_r, Inches(6.98), Inches(1.8), Inches(5.6), Inches(4.8), font_size=13.5)

    # =========================================================================
    # SLIDE 10: Strategic Recommendations
    # =========================================================================
    slide = prs.slides.add_slide(blank_layout)
    apply_background(slide)
    add_header(slide, "Data-Driven Strategic Recommendations")
    
    bullets_l = [
        "1. Upsell & Upgrade Incentives",
        "• Build in-product upgrade paths to transition long-term, stable Professional plan users to Enterprise plan.",
        "• Promote migrations from Basic to Professional for users who have crossed 6 months of tenure, as Basic has a higher churn risk (18%).",
        "2. Customer Success Prioritization",
        "• Dedicate account managers to the top 20% high-value customers (such as Apple, Boeing) to mitigate concentration risk (65% of revenue).",
        "• Build churn triggers based on application usage logs."
    ]
    add_bullet_points(slide, bullets_l, Inches(0.75), Inches(1.8), Inches(5.6), Inches(4.8), font_size=13)
    
    bullets_r = [
        "3. Focus Customer Acquisition Costs (CAC)",
        "• Shift marketing and sales budgets away from SMB acquisition and allocate towards Enterprise and Strategic clients in APAC and EMEA where LTV is highest.",
        "4. Pricing Optimization",
        "• Conduct pricing sensitivity research on the Basic plan.",
        "• Introduce an annual subscription option with a 15% discount for Basic users to extend tenure beyond the average 8-month churn boundary."
    ]
    add_bullet_points(slide, bullets_r, Inches(6.98), Inches(1.8), Inches(5.6), Inches(4.8), font_size=13)

    # Save presentation
    output_path = "Presentation.pptx"
    prs.save(output_path)
    print(f"PowerPoint Presentation saved to {output_path}")

if __name__ == "__main__":
    create_presentation()
