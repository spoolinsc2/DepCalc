import streamlit as st

# Set up page configuration
st.set_page_config(
    page_title="Truck Tax Strategy Simulator",
    page_icon="🚚",
    layout="centered"
)

# App Title & Overview
st.title("🚚 Truck Tax Strategy Simulator")
st.markdown("""
This app simulates the tax and operational impact of buying a business vehicle for your S-Corp, 
based on the **'Just Buy It Strat'** guidelines. Input your scenario parameters below to see your 
first-year write-off and cash savings.
""")

st.sidebar.header("🔧 Scenario Inputs")

# Input 1: Purchase Price
purchase_price = st.sidebar.number_input(
    "Vehicle Purchase Price ($)", 
    min_value=10000, 
    max_value=250000, 
    value=80000, 
    step=5000,
    format="%d"
)

# Input 2: Weight Class
weight_class = st.sidebar.selectbox(
    "Vehicle Weight Class (GVWR)",
    options=["Heavy (Over 6,000 lbs)", "Light (Under 6,000 lbs)"],
    help="Check the driver's side door jamb for the Gross Vehicle Weight Rating."
)

# Input 3: Business Use Percentage
business_use = st.sidebar.slider(
    "Business Use Percentage (%)", 
    min_value=0, 
    max_value=100, 
    value=100,
    step=5
)

# Input 4: Estimated Marginal Tax Rate
tax_rate = st.sidebar.slider(
    "Your Marginal Tax Rate (Personal + State %)", 
    min_value=10, 
    max_value=50, 
    value=35,
    step=1
)

# --- TAX LOGIC ENGINE ---
is_heavy = "Heavy" in weight_class
deduction = 0.0
warning_message = None
status_type = "info"

# 1. Check the 50% Cliff rule
if business_use <= 50:
    deduction = 0.0  # Section 179 completely lost
    warning_message = "⚠️ **The 50% Cliff Warning:** Because your business use is 50% or lower, you lose Section 179 upfront write-offs completely. You are forced to use standard, slow, straight-line depreciation over 5+ years."
    status_type = "error"
else:
    # Calculate base prorated value
    prorated_value = purchase_price * (business_use / 100.0)
    
    if is_heavy:
        # Heavy trucks get full 100% bonus/Sec 179 write off on the business portion
        deduction = prorated_value
    else:
        # Light trucks are capped at $20,200 max first-year total (Luxury vehicle cap)
        luxury_cap = 20200
        if prorated_value > luxury_cap:
            deduction = luxury_cap
            warning_message = f"💡 **Luxury Vehicle Cap Applied:** Light trucks under 6,000 lbs are capped at a maximum of **$20,200** for the first year. The remaining **${prorated_value - luxury_cap:,.0f}** of your business portion must be depreciated slowly over future years."
            status_type = "warning"
        else:
            deduction = prorated_value

# Calculate actual cash savings based on tax rate
cash_savings = deduction * (tax_rate / 100.0)
net_cost = purchase_price - cash_savings

# --- DISPLAY RESULTS ---
st.header("📊 Financial Simulation Results")

col1, col2, col3 = st.columns(3)
with col1:
    st.metric(
        label="Year 1 Tax Deduction", 
        value=f"${deduction:,.0f}",
        help="Amount subtracted immediately from your corporate net profit passing through to your personal 1040."
    )
with col2:
    st.metric(
        label="Estimated Cash Saved", 
        value=f"${cash_savings:,.0f}",
        delta=f"{tax_rate}% Tax Tier",
        delta_color="off"
    )
with col3:
    st.metric(
        label="Effective Net Cost", 
        value=f"${net_cost:,.0f}",
        help="The actual out-of-pocket cost of the truck after immediate tax savings."
    )

# Display dynamic logic warnings or notes if they exist
if warning_message:
    if status_type == "error":
        st.error(warning_message)
    elif status_type == "warning":
        st.warning(warning_message)
else:
    st.success("✅ **Tax Jackpot Optimization:** Your scenario maximally leverages upfront write-offs for Year 1 under current guidelines!")

# Visual Progress/Comparison Bar
st.subheader("Deduction Efficiency")
efficiency = (deduction / purchase_price) * 100
st.progress(efficiency / 100.0)
st.caption(f"You are writing off **{efficiency:.1f}%** of the total vehicle purchase price in Year 1.")

# --- CRITICAL COMPLIANCE CHECKLIST ---
st.markdown("---")
st.header("📋 Mandatory Operational Checklist")
st.markdown("""
To legally claim the deductions shown above and protect your S-Corp during an IRS audit, you must execute the following steps exactly:
""")

# Interactive checklist for the user
chk1 = st.checkbox("**Corporate Titling & Registration:** The vehicle must be titled, registered, and insured exclusively under the LLC/S-Corp name.")
chk2 = st.checkbox("**Contemporaneous Mileage Log:** You must maintain a precise logbook tracking dates, client destinations, and business vs. personal miles to defend against the 'commuting' trap.")
chk3 = st.checkbox("**Clean Books Coordination:** Ensure your Form 4562 depreciation schedule matches your S-Corp balance sheet to avoid driving up CPA cleanup billing.")

if chk1 and chk2 and chk3:
    st.balloons()
    st.success("🎉 audit-ready status achieved! Your documentation strategy matches your tax deductions.")
else:
    st.info("💡 Check all three items above to see if your operational execution matches your strategy math.")