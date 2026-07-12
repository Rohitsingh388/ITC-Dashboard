import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Daily Visits Dashboard",
    layout="wide"
)

# Load Data
@st.cache_data
def load_data():
    df = pd.read_excel("ITC_Realistic_3_Month_Visit_Dataset_Approx_800_Rows.xlsx")
    df["Visit Date"] = pd.to_datetime(df["Visit Date"])
    return df

df = load_data()

# ---------------- Sidebar ---------------- #

st.sidebar.header("Filters")

market = st.sidebar.multiselect(
    "Market",
    df["Market"].unique(),
    default=df["Market"].unique()
)

product = st.sidebar.multiselect(
    "Product",
    df["Product"].unique(),
    default=df["Product"].unique()
)

week = st.sidebar.multiselect(
    "Week",
    df["Week"].unique(),
    default=df["Week"].unique()
)

filtered = df[
    (df["Market"].isin(market)) &
    (df["Product"].isin(product)) &
    (df["Week"].isin(week))
]

# ---------------- KPIs ---------------- #

st.title("📊 Daily Visits Dashboard")

c1, c2, c3, c4, c5, c6 = st.columns(6)

c1.metric("Visits", len(filtered))
c2.metric("Billing Value", f"₹{filtered['Billing Value (₹)'].sum():,.0f}")
c3.metric("Avg Strike Rate", f"{filtered['Strike Rate (%)'].mean():.1f}%")
c4.metric("Avg CRHI", f"{filtered['CRHI'].mean():.2f}")
c5.metric("Sales Calls", int(filtered["Sales Calls"].sum()))

app = (
    (filtered["App Compliance"] == "Yes").mean()*100
)

c6.metric("App Compliance", f"{app:.1f}%")

# ---------------- Charts ---------------- #

col1, col2 = st.columns(2)

with col1:
    fig = px.bar(
        filtered.groupby("Market")["Billing Value (₹)"].sum().reset_index(),
        x="Market",
        y="Billing Value (₹)",
        title="Billing Value by Market"
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    fig = px.bar(
        filtered.groupby("Product")["Strike Rate (%)"].mean().reset_index(),
        x="Product",
        y="Strike Rate (%)",
        color="Strike Rate (%)",
        title="Average Strike Rate by Product"
    )
    st.plotly_chart(fig, use_container_width=True)

col3, col4 = st.columns(2)

with col3:
    trend = filtered.groupby("Visit Date")["Billing Value (₹)"].sum().reset_index()

    fig = px.line(
        trend,
        x="Visit Date",
        y="Billing Value (₹)",
        markers=True,
        title="Daily Billing Trend"
    )
    st.plotly_chart(fig, use_container_width=True)

with col4:
    fig = px.pie(
        filtered,
        names="Stock-Out Risk",
        title="Stock-Out Risk"
    )
    st.plotly_chart(fig, use_container_width=True)

col5, col6 = st.columns(2)

with col5:
    fig = px.pie(
        filtered,
        names="Billing Status",
        hole=0.5,
        title="Billing Status"
    )
    st.plotly_chart(fig, use_container_width=True)

with col6:
    fig = px.pie(
        filtered,
        names="App Compliance",
        hole=0.5,
        title="App Compliance"
    )
    st.plotly_chart(fig, use_container_width=True)

fig = px.scatter(
    filtered,
    x="Strike Rate (%)",
    y="Billing Value (₹)",
    color="Market",
    size="Sales Calls",
    hover_data=["Outlet Code"],
    title="Strike Rate vs Billing Value"
)

st.plotly_chart(fig, use_container_width=True)

fig = px.histogram(
    filtered,
    x="Retailer Feedback Score",
    nbins=5,
    title="Retailer Feedback Distribution"
)

st.plotly_chart(fig, use_container_width=True)

st.subheader("Detailed Data")

st.dataframe(filtered, use_container_width=True)

csv = filtered.to_csv(index=False)

st.download_button(
    "Download CSV",
    csv,
    "daily_visits.csv",
    "text/csv"
)