from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Last Mile Logistics Audit", page_icon="📦", layout="wide")

DATA_DIR = Path(__file__).parent
REPO_URL = "https://github.com/Kabi12Blessing/AmaliTech-DEG-Project-based-challenges/tree/main/data-engineering/Logistics-auditor"

INK = "#14213D"
TEXT = "#1C2430"
MUTED = "#5B6575"
GRID = "#EDF0F4"
NEUTRAL = "#C9CED6"
ON_TIME = "#3A7CA5"
LATE = "#E9A800"
SUPER_LATE = "#B3261E"
DEEP_RED = "#7A1712"
STATUS_COLORS = {"On Time": ON_TIME, "Late": LATE, "Super Late": SUPER_LATE}
PLOT_CONFIG = {"displayModeBar": False}

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=Newsreader:opsz,wght@6..72,400;6..72,500&display=swap');

    .stApp, .stApp p, .stApp li, .stApp label, .stApp input, .stApp button {
        font-family: 'IBM Plex Sans', sans-serif;
        color: #1C2430;
    }
    [data-testid="stMainBlockContainer"], .block-container {
        max-width: 1040px;
        padding-top: 3.5rem;
        padding-bottom: 5rem;
    }
    [data-testid="stHeaderActionElements"] {display: none;}

    .stApp h1, .stApp h2, .stApp h3 {
        font-family: 'Newsreader', Georgia, serif;
        color: #14213D;
        font-weight: 500;
        letter-spacing: -0.01em;
    }
    .stApp h1 {font-size: 3.4rem; line-height: 1.05; margin-bottom: 0.6rem;}
    .stApp h2 {font-size: 2.1rem; line-height: 1.15; margin-top: 4.5rem; margin-bottom: 0.4rem;}
    .stApp h3 {font-size: 1.3rem; line-height: 1.3; margin-top: 1.2rem; margin-bottom: 0.2rem;}

    .deck {
        font-family: 'Newsreader', Georgia, serif;
        font-size: 1.7rem;
        line-height: 1.35;
        color: #14213D;
        max-width: 30em;
        margin: 0 0 1.6rem 0;
    }
    .lede {font-size: 1.08rem; line-height: 1.75; max-width: 66ch; margin-bottom: 1rem;}
    .finding {font-size: 1.15rem; line-height: 1.65; max-width: 64ch; margin: 0.4rem 0 1.4rem 0;}
    .note {font-size: 0.93rem; line-height: 1.65; color: #5B6575; max-width: 74ch; margin: 0.2rem 0 0 0;}
    .small-title {font-weight: 600; font-size: 1rem; color: #14213D; margin: 0.6rem 0 0 0;}
    .figures {display: flex; gap: 2.5rem; flex-wrap: wrap; margin: 2.4rem 0 0.5rem 0;}
    .figures > div {flex: 1 1 0; min-width: 10.5rem;}
    .figures .num {font-family: 'Newsreader', Georgia, serif; font-size: 2.6rem; line-height: 1; color: #14213D;}
    .figures .lbl {font-size: 0.93rem; line-height: 1.45; color: #5B6575; margin-top: 0.45rem;}
    .rec p {font-size: 1rem; line-height: 1.7; color: #1C2430; max-width: 46ch;}
    .about p, .about li {font-size: 0.95rem; line-height: 1.7; color: #5B6575;}
    .filtered {font-size: 0.95rem; color: #5B6575; margin-top: 2.5rem;}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_data():
    orders = pd.read_csv(DATA_DIR / "dashboard_data.csv")
    orders["Is_Low_Score"] = orders["review_score"].le(2).astype(float).where(orders["review_score"].notna())
    complaints = pd.read_csv(DATA_DIR / "dashboard_complaints.csv")
    categories = pd.read_csv(DATA_DIR / "dashboard_categories.csv")
    return orders, complaints, categories


def text(html, css_class):
    st.markdown(f'<div class="{css_class}">{html}</div>', unsafe_allow_html=True)


def style(fig, height=420):
    fig.update_layout(
        height=height,
        font=dict(family="IBM Plex Sans, sans-serif", size=13, color=TEXT),
        plot_bgcolor="white", paper_bgcolor="white",
        margin=dict(l=0, r=20, t=20, b=10),
        showlegend=False,
        hoverlabel=dict(font_family="IBM Plex Sans, sans-serif", bgcolor="white"),
    )
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor=GRID, title_font_color=MUTED, ticks="")
    fig.update_yaxes(showgrid=False, zeroline=False, gridcolor=GRID, title_font_color=MUTED, ticks="")
    return fig


def bars_only(fig):
    fig.update_xaxes(showticklabels=False, title_text="", showline=False)
    return fig


def show(fig, container=st):
    container.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)


def late_rate_by(data, column):
    out = (
        data.groupby(column)
        .agg(orders=("Is_Late", "size"), late_orders=("Is_Late", "sum"), pct_late=("Is_Late", "mean"))
        .reset_index()
    )
    out["pct_late"] = out["pct_late"] * 100
    return out


def month_name(period):
    return pd.Period(period, freq="M").strftime("%B %Y")


orders, complaints, categories = load_data()

# National figures used in the introduction (not affected by the filters)
reviewed_all = orders[orders["review_score"].notna()]
national_late = orders["Is_Late"].mean() * 100
share_orders_late = reviewed_all["Is_Late"].mean() * 100
share_bad_from_late = reviewed_all.loc[reviewed_all["Is_Low_Score"] == 1, "Is_Late"].mean() * 100
northeast_late = late_rate_by(orders, "Region").set_index("Region").loc["Northeast", "pct_late"]
score_by_status = reviewed_all.groupby("Delivery_Status")["review_score"].mean()
first_month = month_name(orders["purchase_month"].min())
last_month = month_name(orders["purchase_month"].max())

# Sidebar filters
st.sidebar.markdown("### Filter the story")
st.sidebar.write("Look at one region or a few states. The charts and findings below update to match.")
regions = sorted(orders["Region"].unique())
chosen_regions = st.sidebar.multiselect("Region", regions, placeholder="All regions") or regions
states = sorted(orders.loc[orders["Region"].isin(chosen_regions), "customer_state"].unique())
chosen_states = st.sidebar.multiselect("State", states, placeholder="All states") or states
st.sidebar.caption("The introduction always describes the whole country. Comment topics and product categories are national figures.")

df = orders[orders["Region"].isin(chosen_regions) & orders["customer_state"].isin(chosen_states)]
reviewed = df[df["review_score"].notna()].copy()

# Introduction
st.title("Last Mile Logistics Audit")
text(
    "Late deliveries are concentrated in a few regions, and they are behind a third of all bad reviews.",
    "deck",
)
text(
    f"Veridi Logistics ships orders for thousands of online sellers. Its CEO noticed a rise in negative "
    f"reviews and suspected delivery was the cause, in particular delivery dates that customers cannot rely on. "
    f"She wanted to know whether the problem is happening everywhere or only in certain regions.",
    "lede",
)
text(
    f"This audit looks at {len(orders):,} delivered orders from the Olist marketplace in Brazil, placed between "
    f"{first_month} and {last_month}. Each order was matched with its customer's location and review score, "
    f"then compared against the delivery date the customer was promised. The sections below follow the "
    f"analysis in order: where orders arrive late, what that does to reviews, why it happens, and what to do about it.",
    "lede",
)
st.markdown(
    f"""
    <div class="figures">
      <div><div class="num">{national_late:.1f}%</div><div class="lbl">of orders arrived after the promised date</div></div>
      <div><div class="num">{northeast_late:.1f}%</div><div class="lbl">late in the Northeast, the worst region</div></div>
      <div><div class="num">{share_bad_from_late:.0f}%</div><div class="lbl">of 1-2 star reviews came from late orders, which are only {share_orders_late:.0f}% of orders</div></div>
      <div><div class="num">{score_by_status['Super Late']:.1f}</div><div class="lbl">average stars for orders more than 5 days late, against {score_by_status['On Time']:.1f} when on time</div></div>
    </div>
    """,
    unsafe_allow_html=True,
)

if df.empty:
    st.warning("No orders match this selection. Change the filters in the sidebar.")
    st.stop()
if len(df) < len(orders):
    text(f"The sections below are showing {len(df):,} orders from your selection.", "filtered")

# Where orders arrive late
st.header("Where orders arrive late")
by_state = late_rate_by(df, "customer_state").sort_values("pct_late")
worst = by_state.iloc[-1]
best = by_state.iloc[0]
if len(by_state) > 1:
    text(
        f"Lateness depends heavily on where the customer lives. The share of late orders ranges from "
        f"{best['pct_late']:.1f}% in {best['customer_state']} to {worst['pct_late']:.1f}% in {worst['customer_state']}, "
        f"against a national average of {national_late:.1f}%.",
        "finding",
    )
else:
    text(
        f"{worst['pct_late']:.1f}% of orders to {worst['customer_state']} arrived late, against a national average "
        f"of {national_late:.1f}%.",
        "finding",
    )
colors = [SUPER_LATE if v > national_late else NEUTRAL for v in by_state["pct_late"]]
fig = px.bar(
    by_state, x="pct_late", y="customer_state", orientation="h",
    text=by_state["pct_late"].map("{:.1f}%".format),
    custom_data=["orders", "late_orders"],
    labels={"pct_late": "Share of orders delivered late (%)", "customer_state": ""},
)
fig.update_traces(marker_color=colors, textposition="outside", cliponaxis=False,
                  hovertemplate="%{y}: %{x:.1f}% late<br>%{customdata[1]:,} of %{customdata[0]:,} orders<extra></extra>")
fig.add_vline(x=national_late, line_dash="dot", line_color=MUTED)
show(bars_only(style(fig, height=max(320, 23 * len(by_state)))))
text(
    f"Red bars are states doing worse than the national average of {national_late:.1f}%, which is the dotted line. "
    "Hover over a bar to see how many orders it is based on. "
    "States with very few orders, such as RR with 41, can look extreme by chance, so it helps to look at regions too.",
    "note",
)

by_region = late_rate_by(df, "Region").sort_values("pct_late")
st.subheader("By region")
fig = px.bar(
    by_region, x="pct_late", y="Region", orientation="h",
    text=by_region["pct_late"].map("{:.1f}%".format), custom_data=["orders"],
    labels={"pct_late": "Share of orders delivered late (%)", "Region": ""},
)
fig.update_traces(marker_color=[SUPER_LATE if v > national_late else NEUTRAL for v in by_region["pct_late"]],
                  textposition="outside", cliponaxis=False,
                  hovertemplate="%{y}: %{x:.1f}% late, %{customdata[0]:,} orders<extra></extra>")
fig.add_vline(x=national_late, line_dash="dot", line_color=MUTED)
show(bars_only(style(fig, height=60 + 42 * len(by_region))))

# What lateness does to reviews
st.header("What lateness does to reviews")
status = (
    reviewed.groupby("Delivery_Status")
    .agg(orders=("review_score", "size"), avg_score=("review_score", "mean"), pct_low=("Is_Low_Score", "mean"))
    .reindex(["On Time", "Late", "Super Late"]).dropna(how="all").reset_index()
)
status["pct_low"] = status["pct_low"] * 100
s = status.set_index("Delivery_Status")
if {"On Time", "Super Late"}.issubset(s.index):
    text(
        f"Customers notice the moment a promise is missed. Only {s.loc['On Time', 'pct_low']:.0f}% of on-time orders "
        f"get a 1-2 star review. For orders more than five days late it is {s.loc['Super Late', 'pct_low']:.0f}%, "
        f"and the average score falls from {s.loc['On Time', 'avg_score']:.2f} to {s.loc['Super Late', 'avg_score']:.2f}.",
        "finding",
    )
left, right = st.columns(2, gap="large")
left.markdown('<p class="small-title">Share of orders with a 1-2 star review</p>', unsafe_allow_html=True)
fig = px.bar(
    status, x="Delivery_Status", y="pct_low", text=status["pct_low"].map("{:.0f}%".format),
    custom_data=["avg_score", "orders"], labels={"pct_low": "", "Delivery_Status": ""},
)
fig.update_traces(marker_color=[STATUS_COLORS[x] for x in status["Delivery_Status"]],
                  textposition="outside", cliponaxis=False,
                  hovertemplate="%{x}: %{y:.0f}% bad reviews<br>Average score %{customdata[0]:.2f}<extra></extra>")
fig.update_yaxes(range=[0, 100], showticklabels=False)
fig.update_xaxes(showgrid=False)
show(style(fig, height=360), left)

right.markdown('<p class="small-title">Average review score by days late</p>', unsafe_allow_html=True)
by_day = (
    reviewed.assign(days_late=-reviewed["Days_Difference"])
    .groupby("days_late").agg(orders=("review_score", "size"), avg_score=("review_score", "mean"))
    .reset_index()
)
by_day = by_day[by_day["days_late"].between(-20, 20) & (by_day["orders"] >= 30)]
fig = px.line(by_day, x="days_late", y="avg_score", markers=True, custom_data=["orders"],
              labels={"days_late": "Days after the promised date", "avg_score": ""})
fig.update_traces(line_color=INK, marker_size=5,
                  hovertemplate="%{x} days: average %{y:.2f} stars (%{customdata[0]:,} orders)<extra></extra>")
fig.add_vline(x=0, line_dash="dot", line_color=MUTED, annotation_text="Promised date", annotation_font_color=MUTED)
fig = style(fig, height=360)
fig.update_yaxes(range=[1, 5], showgrid=True)
show(fig, right)
text(
    "On time means the order arrived on or before the promised date, late means one to five days after, and super late "
    "means more than five days after. On the right, negative days mean the order arrived early. Scores barely change "
    "while orders are early, then drop sharply in the first week after the promised date.",
    "note",
)

# Why some states are late more often
st.header("Why some states are late more often")
promise = (
    df.groupby("customer_state")
    .agg(orders=("Is_Late", "size"), promised_days=("promised_days", "mean"),
         actual_days=("actual_days", "mean"), pct_late=("Is_Late", "mean"), region=("Region", "first"))
    .reset_index()
)
promise["margin"] = promise["promised_days"] - promise["actual_days"]
promise["pct_late"] = promise["pct_late"] * 100
tight = promise.sort_values("margin").head(3)
summary = (
    f"Most delivery promises are cautious. A typical order arrives about {df['Days_Difference'].mean():.0f} days before "
    f"the date the customer was given."
)
if len(tight) == 3:
    summary += (
        f" The exception is where it matters most: in {tight['customer_state'].iloc[0]}, {tight['customer_state'].iloc[1]} "
        f"and {tight['customer_state'].iloc[2]} the promise leaves only {tight['margin'].min():.0f} to "
        f"{tight['margin'].max():.0f} days of margin, and these are among the states with the most late orders."
    )
text(summary, "finding")
promise["group"] = promise["region"].eq("Northeast").map({True: "Northeast", False: "Other regions"})
fig = px.scatter(
    promise, x="margin", y="pct_late", size="orders", text="customer_state", color="group",
    color_discrete_map={"Northeast": SUPER_LATE, "Other regions": ON_TIME}, size_max=46,
    custom_data=["promised_days", "actual_days", "orders"],
    labels={"margin": "Days of margin between actual delivery and promised date", "pct_late": "Share of orders delivered late (%)"},
)
fig.update_traces(textposition="top center", textfont_size=11, marker_opacity=0.75,
                  hovertemplate="%{text}: %{y:.1f}% late<br>Promised %{customdata[0]:.0f} days, "
                                "delivered in %{customdata[1]:.0f}<br>%{customdata[2]:,} orders<extra></extra>")
fig = style(fig, height=500)
fig.update_yaxes(showgrid=True)
fig.update_layout(showlegend=True, legend=dict(orientation="h", y=1.08, x=0, title_text=""))
show(fig)
text(
    "Each circle is a state, sized by its number of orders. States further left are given the least extra time "
    "compared with how long delivery really takes, and they are late most often. Northern states such as AM and RO "
    "are promised 40 days or more, so their orders are rarely late even though delivery there is slow.",
    "note",
)

st.subheader("When it got worse")
monthly = (
    reviewed.groupby("purchase_month")
    .agg(orders=("review_score", "size"), late=("Is_Late", "mean"), low=("Is_Low_Score", "mean"))
    .reset_index()
)
monthly = monthly[monthly["orders"] >= 100]
monthly["month"] = pd.PeriodIndex(monthly["purchase_month"], freq="M").to_timestamp()
long = monthly.melt(id_vars=["month", "orders"], value_vars=["late", "low"], var_name="measure", value_name="share")
long["share"] = long["share"] * 100
long["measure"] = long["measure"].map({"late": "Delivered late", "low": "1-2 star reviews"})
fig = px.line(long, x="month", y="share", color="measure", markers=True,
              color_discrete_map={"Delivered late": SUPER_LATE, "1-2 star reviews": INK},
              labels={"month": "", "share": "Share of orders (%)"})
fig.update_traces(marker_size=5, hovertemplate="%{x|%B %Y}: %{y:.1f}%<extra></extra>")
fig = style(fig, height=380)
fig.update_yaxes(showgrid=True)
fig.update_layout(showlegend=True, legend=dict(orientation="h", y=1.1, x=0, title_text=""))
show(fig)
text(
    "The two lines move together. Late deliveries and bad reviews both rose in November 2017, around Black Friday, "
    "and again in February and March 2018, then returned to normal. Months with fewer than 100 reviewed orders are left out.",
    "note",
)

# Other causes
st.header("What else drives bad reviews")
reviewed["situation"] = reviewed["Delivery_Status"]
on_time = reviewed["Delivery_Status"] == "On Time"
reviewed.loc[on_time, "situation"] = "On time, " + reviewed.loc[on_time, "Seller_Type"].str.lower()
drivers = (
    reviewed.groupby("situation")["Is_Low_Score"].mean().mul(100)
    .reindex(["On time, one seller", "Late", "On time, several sellers", "Super Late"])
    .dropna().reset_index(name="pct_low")
)
d = drivers.set_index("situation")["pct_low"]
if {"On time, one seller", "On time, several sellers"}.issubset(d.index):
    text(
        f"About two thirds of bad reviews come from orders that arrived on time. One group stands out: orders with items "
        f"from more than one seller get a 1-2 star review {d['On time, several sellers']:.0f}% of the time even when they "
        f"arrive on time, compared with {d['On time, one seller']:.0f}% for orders from a single seller.",
        "finding",
    )
left, right = st.columns(2, gap="large")
left.markdown('<p class="small-title">Share of orders with a 1-2 star review</p>', unsafe_allow_html=True)
driver_colors = {"On time, one seller": NEUTRAL, "Late": LATE, "On time, several sellers": SUPER_LATE, "Super Late": DEEP_RED}
fig = px.bar(drivers, x="pct_low", y="situation", orientation="h",
             text=drivers["pct_low"].map("{:.0f}%".format), labels={"pct_low": "", "situation": ""})
fig.update_traces(marker_color=[driver_colors[x] for x in drivers["situation"]], textposition="outside",
                  cliponaxis=False, hovertemplate="%{y}: %{x:.0f}%<extra></extra>")
fig = bars_only(style(fig, height=300))
fig.update_xaxes(range=[0, 100])
show(fig, left)

right.markdown('<p class="small-title">What unhappy customers write about</p>', unsafe_allow_html=True)
topics = complaints.sort_values("pct_of_bad_comments")
fig = px.bar(topics, x="pct_of_bad_comments", y="topic", orientation="h",
             text=topics["pct_of_bad_comments"].map("{:.0f}%".format), labels={"pct_of_bad_comments": "", "topic": ""})
fig.update_traces(marker_color=INK, textposition="outside", cliponaxis=False,
                  hovertemplate="%{y}: %{x:.0f}% of comments<extra></extra>")
fig = bars_only(style(fig, height=300))
fig.update_xaxes(range=[0, topics["pct_of_bad_comments"].max() * 1.2])
show(fig, right)
text(
    "Multi-seller orders arrive in separate parcels, so part of the order can still be missing when it is marked delivered. "
    "On the right are the topics found in the written comments of 1-2 star reviews across the country, using Portuguese "
    "keywords. A comment can mention several topics, so the percentages do not add up to 100. Delivery problems come first, "
    "followed by returns and seller service, missing or wrong items, and product defects.",
    "note",
)

st.subheader("Product type matters much less than location")
top_categories = categories.sort_values("pct_late", ascending=False).head(10).sort_values("pct_late")
top_categories["category"] = top_categories["category"].str.replace("_", " ").str.capitalize()
fig = px.bar(top_categories, x="pct_late", y="category", orientation="h",
             text=top_categories["pct_late"].map("{:.1f}%".format), custom_data=["orders", "avg_score"],
             labels={"pct_late": "Share of orders delivered late (%)", "category": ""})
fig.update_traces(marker_color=NEUTRAL, textposition="outside", cliponaxis=False,
                  hovertemplate="%{y}: %{x:.1f}% late<br>%{customdata[0]:,} orders, average score %{customdata[1]:.2f}<extra></extra>")
fig.add_vline(x=national_late, line_dash="dot", line_color=MUTED)
show(bars_only(style(fig, height=380)))
text(
    f"These are the ten product categories with the highest late rates, out of {len(categories)} with at least 300 orders. "
    "The dotted line is the national average. "
    "Even the worst category is far closer to the national average than the worst states are, and furniture is not "
    "clearly harder to deliver than electronics.",
    "note",
)

# Recommendations
st.header("What to do next")
recs = [
    ("Give the Northeast more realistic delivery dates",
     "In AL, MA and SE, orders take 21 to 25 days to arrive but the promised date leaves only 9 to 10 days of margin, "
     "less than most states. Adding a few days to the estimate there would mean fewer orders arrive late. Over time, "
     "reviewing the carriers used for these routes would make deliveries faster."),
    ("Prepare for busy periods",
     "Late deliveries jumped in November 2017, when orders rose by more than 60%. Before Black Friday and similar peaks, "
     "arrange extra delivery capacity and add a few days to promised dates."),
    ("Treat orders from several sellers as one delivery",
     "Even when they arrive on time, these orders get bad reviews more often than orders that are one to five days late. "
     "Tell customers at checkout that items will come separately, give a date for each parcel, and mark the order "
     "delivered only when everything has arrived."),
    ("Follow up with sellers who get repeated complaints",
     "Many bad reviews of on-time orders are about wrong or missing items and slow returns or refunds. Track which "
     "sellers receive these complaints most often and act on repeat cases."),
]
for row in (recs[:2], recs[2:]):
    cols = st.columns(2, gap="large")
    for col, (title, body) in zip(cols, row):
        col.markdown(f'<div class="rec"><h3>{title}</h3><p>{body}</p></div>', unsafe_allow_html=True)

# About the data
st.header("About the data")
left, right = st.columns(2, gap="large")
left.markdown(
    f"""<div class="about">
<p>The data is the public Olist Brazilian e-commerce dataset. Orders, reviews, customers, order items, products and
category names were joined into one table with one row per order.</p>
<p>Only orders marked delivered that also have a delivery date are included ({len(orders):,} orders). Fourteen orders
whose status did not match their delivery date were left out. When an order had more than one review, the most recent
one was kept. Dates were compared without the time of day, so an order delivered on the promised day counts as on time.</p>
</div>""",
    unsafe_allow_html=True,
)
right.markdown(
    f"""<div class="about">
<p>These results show strong links between late delivery and bad reviews, but the data cannot prove that one causes the
other. Comment topics come from keyword searches in Portuguese and are approximate. The brief does not say where the
distribution centre is, so the analysis assumes most orders ship from the Southeast.</p>
<p>The full notebook, code and cleaning steps are on <a href="{REPO_URL}">GitHub</a>.</p>
</div>""",
    unsafe_allow_html=True,
)
