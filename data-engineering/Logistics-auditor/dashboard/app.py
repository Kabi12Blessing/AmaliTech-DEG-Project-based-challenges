from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Last Mile Logistics Auditor", layout="wide")

DATA_DIR = Path(__file__).parent


@st.cache_data
def load_data():
    orders = pd.read_csv(DATA_DIR / "dashboard_data.csv")
    complaints = pd.read_csv(DATA_DIR / "dashboard_complaints.csv")
    categories = pd.read_csv(DATA_DIR / "dashboard_categories.csv")
    return orders, complaints, categories


orders, complaints, categories = load_data()
national_late = orders["Is_Late"].mean() * 100

# Sidebar filters
st.sidebar.header("Filters")
regions = sorted(orders["Region"].unique())
chosen_regions = st.sidebar.multiselect("Region", regions, default=regions)
states = sorted(orders.loc[orders["Region"].isin(chosen_regions), "customer_state"].unique())
chosen_states = st.sidebar.multiselect("State", states, default=states)
st.sidebar.caption("Filters apply to every chart except the comment topics and product categories.")

df = orders[orders["Region"].isin(chosen_regions) & orders["customer_state"].isin(chosen_states)]
if df.empty:
    st.warning("No orders match these filters. Select at least one region and state.")
    st.stop()
reviewed = df[df["review_score"].notna()].copy()
reviewed["Is_Low_Score"] = reviewed["review_score"] <= 2

# Header
st.title("Last Mile Logistics Auditor")
st.write(
    "Veridi Logistics delivery audit using the Olist e-commerce dataset. "
    "Are late deliveries behind the bad reviews, and are some regions worse than others?"
)

# Key numbers
col1, col2, col3, col4 = st.columns(4)
col1.metric("Delivered orders", f"{len(df):,}")
col2.metric("Delivered late", f"{df['Is_Late'].mean() * 100:.1f}%")
col3.metric("Average review score", f"{reviewed['review_score'].mean():.2f} / 5")
col4.metric("1-2 star reviews", f"{reviewed['Is_Low_Score'].mean() * 100:.1f}%")

# 1. Late deliveries by state and region
st.header("1. Where are deliveries late?")
by_state = (
    df.groupby("customer_state")
    .agg(orders=("Is_Late", "size"), pct_late=("Is_Late", "mean"))
    .reset_index()
)
by_state["pct_late"] = (by_state["pct_late"] * 100).round(1)
fig = px.bar(
    by_state.sort_values("pct_late"),
    x="pct_late", y="customer_state", orientation="h",
    hover_data=["orders"],
    labels={"pct_late": "% of orders delivered late", "customer_state": "State"},
    height=650,
)
fig.add_vline(x=national_late, line_dash="dash", line_color="gray",
              annotation_text=f"National average ({national_late:.1f}%)")
st.plotly_chart(fig, width="stretch")

by_region = (
    df.groupby("Region")
    .agg(orders=("Is_Late", "size"), late_orders=("Is_Late", "sum"), pct_late=("Is_Late", "mean"))
    .sort_values("pct_late", ascending=False)
)
by_region["pct_late"] = (by_region["pct_late"] * 100).round(1)
st.subheader("Late deliveries by region")
st.dataframe(by_region, width="stretch")

# 2. Delivery delay vs review scores
st.header("2. Do late deliveries lead to bad reviews?")
left, right = st.columns(2)

status_order = ["On Time", "Late", "Super Late"]
by_status = (
    reviewed.groupby("Delivery_Status")
    .agg(avg_score=("review_score", "mean"), pct_low_score=("Is_Low_Score", "mean"))
    .reindex(status_order)
    .reset_index()
)
by_status["pct_low_score"] = (by_status["pct_low_score"] * 100).round(1)
fig = px.bar(
    by_status, x="Delivery_Status", y="avg_score", text_auto=".2f",
    color="Delivery_Status",
    color_discrete_map={"On Time": "#1D9E75", "Late": "#EF9F27", "Super Late": "#D85A30"},
    hover_data=["pct_low_score"],
    labels={"avg_score": "Average review score (1-5)", "Delivery_Status": ""},
    title="Average review score by delivery status",
)
fig.update_layout(showlegend=False, yaxis_range=[0, 5])
left.plotly_chart(fig, width="stretch")

by_day = (
    reviewed.assign(days_late=-reviewed["Days_Difference"])
    .groupby("days_late")
    .agg(orders=("review_score", "size"), avg_score=("review_score", "mean"))
    .reset_index()
)
by_day = by_day[by_day["days_late"].between(-20, 20) & (by_day["orders"] >= 30)]
fig = px.line(
    by_day, x="days_late", y="avg_score", markers=True,
    labels={"days_late": "Days late (negative = arrived early)", "avg_score": "Average review score"},
    title="Review score by days late",
)
fig.add_vline(x=0, line_dash="dash", line_color="gray", annotation_text="Promised date")
fig.update_layout(yaxis_range=[1, 5])
right.plotly_chart(fig, width="stretch")

# 3. Accuracy of the promised delivery dates
st.header("3. Are the promised delivery dates accurate?")
promise = (
    df.groupby("customer_state")
    .agg(orders=("Is_Late", "size"),
         promised_days=("promised_days", "mean"),
         actual_days=("actual_days", "mean"),
         pct_late=("Is_Late", "mean"))
    .reset_index()
)
promise["buffer_days"] = (promise["promised_days"] - promise["actual_days"]).round(1)
promise["pct_late"] = (promise["pct_late"] * 100).round(1)
fig = px.scatter(
    promise, x="buffer_days", y="pct_late", size="orders", text="customer_state",
    hover_data={"promised_days": ":.1f", "actual_days": ":.1f", "orders": True},
    labels={"buffer_days": "Average days between actual delivery and promised date",
            "pct_late": "% of orders delivered late"},
    title="States with less time between actual and promised delivery have more late orders",
)
fig.update_traces(textposition="top center")
st.plotly_chart(fig, width="stretch")

# 4. Trend over time
st.header("4. When did it get worse?")
monthly = (
    reviewed.groupby("purchase_month")
    .agg(orders=("review_score", "size"),
         pct_late=("Is_Late", "mean"),
         pct_low_score=("Is_Low_Score", "mean"))
    .reset_index()
)
monthly = monthly[monthly["orders"] >= 100]
monthly[["pct_late", "pct_low_score"]] = (monthly[["pct_late", "pct_low_score"]] * 100).round(1)
monthly = monthly.rename(columns={"pct_late": "% late", "pct_low_score": "% 1-2 star reviews"})
fig = px.line(
    monthly, x="purchase_month", y=["% late", "% 1-2 star reviews"], markers=True,
    labels={"purchase_month": "Month of purchase", "value": "%", "variable": ""},
    title="Late deliveries and bad reviews by month",
)
st.plotly_chart(fig, width="stretch")

# 5. Causes of bad reviews
st.header("5. Why do customers leave bad reviews?")
left, right = st.columns(2)

reviewed["group"] = reviewed["Delivery_Status"]
on_time = reviewed["Delivery_Status"] == "On Time"
reviewed.loc[on_time, "group"] = "On time, " + reviewed.loc[on_time, "Seller_Type"].str.lower()
drivers = (
    reviewed.groupby("group")["Is_Low_Score"].mean()
    .mul(100).round(1)
    .reindex(["On time, one seller", "Late", "On time, several sellers", "Super Late"])
    .dropna()
    .reset_index(name="pct_low_score")
)
fig = px.bar(
    drivers, x="pct_low_score", y="group", orientation="h", text_auto=".0f",
    labels={"pct_low_score": "% of orders with a 1-2 star review", "group": ""},
    title="How likely is a bad review?",
)
fig.update_layout(xaxis_range=[0, 100])
left.plotly_chart(fig, width="stretch")

fig = px.bar(
    complaints.sort_values("pct_of_bad_comments"),
    x="pct_of_bad_comments", y="topic", orientation="h", text_auto=".0f",
    labels={"pct_of_bad_comments": "% of 1-2 star comments (can mention several)", "topic": ""},
    title="What unhappy customers write about (all orders)",
)
right.plotly_chart(fig, width="stretch")

# 6. Product categories
st.header("6. Are some product categories late more often?")
fig = px.bar(
    categories.sort_values("pct_late"),
    x="pct_late", y="category", orientation="h",
    hover_data=["orders", "avg_score"],
    labels={"pct_late": "% of orders delivered late", "category": "Product category"},
    title="Late deliveries by product category (categories with 300+ orders, all regions)",
    height=750,
)
fig.add_vline(x=national_late, line_dash="dash", line_color="gray")
st.plotly_chart(fig, width="stretch")

# Key findings
st.header("Key findings")
st.markdown(
    """
- Late deliveries are not spread evenly. The Northeast has the highest late rate, almost double the national rate.
- Late orders are a small share of all orders but cause about a third of all 1-2 star reviews.
- Review scores start dropping as soon as an order passes its promised date.
- The states where the promised date leaves the least room (AL, MA, SE) have the most late deliveries.
- Orders from more than one seller get many bad reviews even when they arrive on time.
- Product category makes much less difference than location.
"""
)
st.caption("Data: Olist Brazilian E-Commerce dataset. Only orders marked delivered with a delivery date are included.")
