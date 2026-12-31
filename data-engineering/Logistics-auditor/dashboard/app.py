import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Last Mile Logistics Audit",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_DIR = Path(__file__).parent
REPO_URL = "https://github.com/Kabi12Blessing/AmaliTech-DEG-Project-based-challenges/tree/main/data-engineering/Logistics-auditor"

# Veridi Logistics palette. Colour meaning is the same on every chart:
# emerald = on time / better than the national rate, yellow = late (1-5 days),
# red = super late (6+ days) / worse than the national rate
FOREST = "#0F3B31"      # Veridi brand green
EMERALD = "#1E8C6A"     # on time / better than the national rate
EMERALD_TEXT = "#16745A"
TEXT = "#1E2B27"
MUTED = "#5D6B66"
MINT = "#EDF5F1"
YELLOW = "#F2B705"      # late (1-5 days)
RED = "#C62E2E"         # super late / worse than the national rate
DEEP_RED = "#7E1616"
GREY = "#C4CDC9"        # neutral comparison
LIGHT_GREY = "#E2E8E5"
ON_DARK = "#D2E3DC"
ON_DARK_MUTED = "#8FB3A6"
GRID = "rgba(11, 37, 69, 0.10)"
FONT = "Archivo, sans-serif"
PLOT_CONFIG = {"displayModeBar": False}

SECTIONS = [
    ("overview", "local_shipping", "Overview", "Overview"),
    ("story-1", "database", "Story 1: The Schema Builder", "Story 1: Schema Builder"),
    ("story-2", "schedule", "Story 2: The Real Delay Calculator", "Story 2: Delay Calculator"),
    ("story-3", "map", "Story 3: The Geographic Heatmap", "Story 3: Geographic Heatmap"),
    ("story-4", "reviews", "Story 4: The Sentiment Correlation", "Story 4: Sentiment Correlation"),
    ("bonus", "translate", "Bonus: The Translation Challenge", "Bonus: Translation"),
    ("choice", "lightbulb", "Candidate's Choice", "Candidate's Choice"),
    ("conclusion", "flag", "Key findings", "Key findings"),
    ("recommendations", "task_alt", "Recommendations", "Recommendations"),
]
LABELS = {anchor: (icon, text) for anchor, icon, text, _ in SECTIONS}

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,100..900&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded:opsz,wght,FILL,GRAD@24,500,0,0&display=block');

    .stApp, .stApp p, .stApp li, .stApp label, .stApp input, .stApp button,
    [data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] * {{font-family: 'Archivo', sans-serif;}}
    .stApp .ms {{font-family: 'Material Symbols Rounded' !important; font-weight: normal; font-style: normal;
                 line-height: 1; letter-spacing: normal; text-transform: none; white-space: nowrap;
                 -webkit-font-feature-settings: 'liga'; font-feature-settings: 'liga';}}
    .stApp p, .stApp li {{color: {TEXT};}}
    [data-testid="stHeader"] {{background: transparent;}}
    [data-testid="stHeaderActionElements"] {{display: none;}}
    [data-testid="stMain"] [data-testid="stVerticalBlock"] {{gap: 0;}}
    [data-testid="stMain"] [class*="st-key-scene"] [data-testid="stVerticalBlock"] {{gap: 0.5rem;}}
    [data-testid="stMainBlockContainer"], .block-container {{max-width: 1040px; padding: 0 2.5rem;}}

    /* Sidebar */
    [data-testid="stSidebar"] {{background: {MINT};}}
    [data-testid="stSidebar"] h3 {{font-size: 1.05rem; font-weight: 700; color: {FOREST}; margin: 0.4rem 0 0.2rem 0;}}
    .in-view {{font-size: 0.95rem; color: {TEXT}; margin: 0.2rem 0 0.6rem 0;}}
    .in-view b {{color: {FOREST};}}
    .nav a {{display: flex; align-items: center; gap: 0.55rem; padding: 0.32rem 0; color: {TEXT};
             text-decoration: none; font-size: 0.92rem; white-space: nowrap;}}
    .nav a:hover {{color: {EMERALD_TEXT};}}
    .nav .ms {{font-size: 1.15rem; color: {EMERALD};}}
    .legend div {{display: flex; align-items: center; gap: 0.55rem; font-size: 0.9rem; color: {TEXT}; padding: 0.18rem 0;}}
    .legend i {{width: 0.8rem; height: 0.8rem; border-radius: 50%; flex: none;}}

    /* Full-width section backgrounds */
    [class*="st-key-scene"] {{
        --bg: white;
        background: var(--bg);
        box-shadow: 0 0 0 100vmax var(--bg);
        clip-path: inset(-1px -100vmax);
        min-height: 82vh;
        display: flex;
        flex-direction: column;
        justify-content: center;
        padding: 10vh 0;
    }}
    .st-key-scene-hero {{--bg: {FOREST}; min-height: 100vh; clip-path: inset(-100vmax -100vmax -1px);}}
    [class*="st-key-scene-story2"], [class*="st-key-scene-story4"], [class*="st-key-scene-choice"] {{--bg: {MINT};}}
    .st-key-scene-recommendations {{--bg: {FOREST};}}
    .anchor {{scroll-margin-top: 2rem;}}

    /* Overview */
    .title {{font-size: clamp(3rem, 6vw, 5.2rem); font-weight: 800; font-stretch: 105%; line-height: 1;
             letter-spacing: -0.03em; color: white; margin: 0 0 1.8rem 0;}}
    .dek {{font-size: 1.22rem; line-height: 1.65; color: {ON_DARK}; max-width: 36em; margin: 0 0 1.8rem 0;}}
    .byline {{font-size: 0.95rem; line-height: 1.6; color: {ON_DARK_MUTED}; margin: 0;}}
    .kpis {{display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 2.5rem; margin-top: 5rem;}}
    .kpis .value {{font-size: clamp(1.7rem, 2.5vw, 2.25rem); font-weight: 800; line-height: 1.05;
                   letter-spacing: -0.02em; color: white; margin: 0 0 0.7rem 0; white-space: nowrap;}}
    .kpis .value.warn {{color: {YELLOW};}}
    .kpis .name {{font-size: 0.95rem; line-height: 1.45; color: {ON_DARK}; margin: 0;}}
    @media (max-width: 900px) {{.kpis {{grid-template-columns: repeat(2, minmax(0, 1fr));}}}}

    /* Section text */
    .label {{display: flex; align-items: center; gap: 0.5rem; font-size: 1rem; font-weight: 600; color: {EMERALD_TEXT};
             margin: 0 0 0.9rem 0;}}
    .label .ms {{font-size: 1.35rem;}}
    .headline {{font-size: clamp(1.8rem, 3vw, 2.4rem); font-weight: 750; line-height: 1.15;
                letter-spacing: -0.02em; color: {FOREST}; margin: 0; padding-bottom: 0.8rem;}}
    .sentence {{font-size: 1.12rem; line-height: 1.6; color: {MUTED}; max-width: 44em; margin: 0; padding-bottom: 1.8rem;}}
    .key {{font-size: 0.88rem; color: {MUTED}; max-width: 320px; margin: -0.5rem auto 0 auto; text-align: center;}}
    .key .bar {{height: 10px; border-radius: 5px; background: linear-gradient(90deg, #FFE9A8, {YELLOW} 35%, #E0602A 70%, {RED});}}
    .key .ticks {{display: flex; justify-content: space-between; margin: 0.3rem 0 0.3rem 0;}}

    /* Join diagram and checks */
    .diagram {{max-width: 960px; margin: 0.5rem 0 1.6rem 0;}}
    .diagram svg text {{font-family: 'Archivo', sans-serif;}}
    .subhead {{font-size: 1.05rem; font-weight: 700; color: {FOREST}; margin: 2rem 0 0.4rem 0;}}
    /* Data checks */
    .check {{display: flex; align-items: center; gap: 0.8rem; padding: 0.55rem 0; max-width: 46em;}}
    .check .ms {{font-size: 1.5rem; color: {EMERALD};}}
    .check .ms.info {{color: {MUTED};}}
    .check .what {{flex: 1; font-size: 1.08rem; color: {TEXT};}}
    .check .result {{font-size: 1.08rem; font-weight: 700; color: {FOREST};}}

    /* Key findings */
    .finding {{display: grid; grid-template-columns: 14rem 1fr; gap: 2rem; align-items: baseline;
                padding: 1.6rem 0; max-width: 52em;}}
    .finding .num {{font-size: clamp(2rem, 3.4vw, 2.8rem); font-weight: 800; letter-spacing: -0.02em; line-height: 1;
                     white-space: nowrap;}}
    .finding .txt {{font-size: 1.15rem; line-height: 1.6; color: {TEXT}; margin: 0;}}
    @media (max-width: 700px) {{.finding {{grid-template-columns: 1fr; gap: 0.6rem;}}}}

    /* Recommendations */
    .st-key-scene-recommendations .label {{color: #9FD3BF;}}
    .st-key-scene-recommendations .headline {{color: white; padding-bottom: 2.2rem;}}
    .recs {{display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 3.2rem 4rem;}}
    .recs .ms {{font-size: 2rem; color: {YELLOW}; display: block; margin: 0 0 0.9rem 0;}}
    .recs .what {{font-size: 1.22rem; font-weight: 700; color: white; margin: 0 0 0.7rem 0; line-height: 1.35;}}
    .recs .why {{font-size: 1.02rem; line-height: 1.65; color: {ON_DARK}; margin: 0 0 1.1rem 0;}}
    .recs .source {{font-size: 0.9rem; color: {ON_DARK_MUTED}; margin: 0;}}
    @media (max-width: 800px) {{.recs {{grid-template-columns: 1fr;}}}}

    .about {{font-size: 0.92rem; line-height: 1.7; color: {MUTED}; max-width: 46em; padding: 4rem 0 5rem 0;}}
    .about p {{color: {MUTED};}}
    .about a {{color: {EMERALD_TEXT};}}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_data():
    orders = pd.read_csv(DATA_DIR / "dashboard_data.csv")
    orders["Is_Low_Score"] = orders["review_score"].le(2).astype(float).where(orders["review_score"].notna())
    orders["Days_Late"] = -orders["Days_Difference"]
    complaints = pd.read_csv(DATA_DIR / "dashboard_complaints.csv")
    categories = pd.read_csv(DATA_DIR / "dashboard_categories.csv")
    categories["category"] = categories["category"].str.replace("_", " ").str.capitalize()
    pipeline = pd.read_csv(DATA_DIR / "dashboard_pipeline.csv")
    checks = pd.read_csv(DATA_DIR / "dashboard_checks.csv", dtype=str)
    with open(DATA_DIR / "brazil_states.geojson", encoding="utf-8") as f:
        brazil = json.load(f)
    return orders, complaints, categories, pipeline, checks, brazil


def html(content, css_class):
    st.markdown(f'<div class="{css_class}">{content}</div>', unsafe_allow_html=True)


def scene(key, section, headline, sentence=None, anchor=False):
    box = st.container(key=f"scene-{key}")
    icon, text = LABELS[section]
    with box:
        if anchor:
            st.markdown(f'<div id="{section}" class="anchor"></div>', unsafe_allow_html=True)
        html(f'<span class="ms">{icon}</span>{text}', "label")
        html(headline, "headline")
        if sentence:
            html(sentence, "sentence")
    return box


def style(fig, height=480):
    fig.update_layout(
        height=height,
        font=dict(family=FONT, size=14, color=TEXT),
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=0, r=60, t=10, b=10),
        showlegend=False,
        hoverlabel=dict(font_family=FONT, bgcolor="white"),
    )
    axis = dict(zeroline=False, showline=False, ticks="", gridcolor=GRID, title_font_color=MUTED,
                tickfont_color=MUTED, showgrid=False)
    fig.update_xaxes(**axis)
    fig.update_yaxes(**axis)
    return fig


def hbar(fig, value_title, height, max_value=None, suffix="%"):
    fig = style(fig, height=height)
    fig.update_traces(textposition="outside", cliponaxis=False, textfont_size=14, marker_line_width=0)
    fig.update_xaxes(title_text=value_title, ticksuffix=suffix, showgrid=True, rangemode="tozero")
    if max_value is not None:
        fig.update_xaxes(range=[0, max_value])
    fig.update_yaxes(title_text="", tickfont=dict(size=14, color=TEXT))
    fig.update_layout(bargap=0.3)
    return fig


def show(fig):
    st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)


def late_rate_by(data, column):
    out = (
        data.groupby(column)
        .agg(orders=("Is_Late", "size"), late_orders=("Is_Late", "sum"), pct_late=("Is_Late", "mean"))
        .reset_index()
    )
    out["pct_late"] = out["pct_late"] * 100
    return out


def heat_color(value, top):
    stops = [(0, (255, 233, 168)), (0.35, (242, 183, 5)), (0.7, (224, 96, 42)), (1, (198, 46, 46))]
    t = min(max(value / top, 0), 1)
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        if t <= t1:
            f = (t - t0) / (t1 - t0)
            return "rgb({},{},{})".format(*[round(a + (b - a) * f) for a, b in zip(c0, c1)])
    return "rgb(198,46,46)"


def state_map(rates, top):
    rate = rates.set_index("customer_state")
    fig = go.Figure()
    for feature in brazil["features"]:
        code = feature["properties"]["state"]
        geom = feature["geometry"]
        polygons = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
        xs, ys = [], []
        for polygon in polygons:
            ring = polygon[0]
            xs += [p[0] for p in ring] + [None]
            ys += [p[1] for p in ring] + [None]
        if code in rate.index:
            row = rate.loc[code]
            fill = heat_color(row["pct_late"], top)
            hover = (f"<b>{feature['properties']['name']} ({code})</b><br>Late delivery rate: {row['pct_late']:.1f}%"
                     f"<br>Late orders: {int(row['late_orders']):,} of {int(row['orders']):,}")
        else:
            fill, hover = LIGHT_GREY, None
        fig.add_trace(go.Scatter(
            x=xs, y=ys, mode="lines", fill="toself", fillcolor=fill, line=dict(color="white", width=1.2),
            hoveron="fills", hoverinfo="text" if hover else "skip", text=hover, name="",
        ))
    fig.update_layout(height=640, margin=dict(l=0, r=0, t=0, b=0), showlegend=False, dragmode=False,
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      hoverlabel=dict(font_family=FONT, bgcolor="white"))
    fig.update_xaxes(visible=False, fixedrange=True)
    fig.update_yaxes(visible=False, fixedrange=True, scaleanchor="x", scaleratio=1)
    return fig


def month_name(period):
    return pd.Period(period, freq="M").strftime("%B %Y")


def names(items):
    items = list(items)
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


orders, complaints, categories, pipeline, checks, brazil = load_data()
state_names = {f["properties"]["state"]: f["properties"]["name"] for f in brazil["features"]}
national_late = orders["Is_Late"].mean() * 100
all_reviewed = orders[orders["review_score"].notna()]

# Sidebar: filters, navigation and colour key
def clear_filters():
    st.session_state["regions"] = []
    st.session_state["states"] = []


st.sidebar.markdown("### Filter the dashboard")
regions = sorted(orders["Region"].unique())
chosen_regions = st.sidebar.multiselect("Region", regions, key="regions", placeholder="All regions") or regions
state_options = sorted(orders.loc[orders["Region"].isin(chosen_regions), "customer_state"].unique())
st.session_state["states"] = [s for s in st.session_state.get("states", []) if s in state_options]
chosen_states = st.sidebar.multiselect(
    "State", state_options, key="states", placeholder="All states",
    format_func=lambda s: f"{state_names.get(s, s)} ({s})",
) or state_options
st.sidebar.button("Clear filters", icon=":material/restart_alt:", on_click=clear_filters, width="stretch")

df = orders[orders["Region"].isin(chosen_regions) & orders["customer_state"].isin(chosen_states)]
st.sidebar.markdown(
    f'<div class="in-view"><b>{len(df):,}</b> of {len(orders):,} delivered orders in view</div>',
    unsafe_allow_html=True,
)
st.sidebar.caption("Story 1, the Bonus, the comment topics, the key findings and the recommendations use "
                   "national data and do not change with the filters.")

st.sidebar.markdown("### Sections")
st.sidebar.markdown(
    '<div class="nav">' + "".join(
        f'<a href="#{anchor}" target="_self"><span class="ms">{icon}</span>{short}</a>' for anchor, icon, _, short in SECTIONS
    ) + "</div>",
    unsafe_allow_html=True,
)
st.sidebar.markdown("### Colour key")
st.sidebar.markdown(
    f'<div class="legend">'
    f'<div><i style="background:{EMERALD}"></i>On time, or better than the national rate</div>'
    f'<div><i style="background:{YELLOW}"></i>Late (1 to 5 days)</div>'
    f'<div><i style="background:{RED}"></i>Super late (6+ days), or worse than the national rate</div>'
    f'<div><i style="background:{GREY}"></i>Comparison or baseline</div></div>',
    unsafe_allow_html=True,
)

if df.empty:
    st.warning("No orders match this selection. Change the filters in the sidebar.")
    st.stop()
reviewed = df[df["review_score"].notna()].copy()
scope = f"{len(df):,} delivered orders" + (" in the selected states" if len(df) < len(orders) else " across Brazil")

# Overview
with st.container(key="scene-hero"):
    st.markdown('<div id="overview" class="anchor"></div>', unsafe_allow_html=True)
    html("Last Mile<br>Logistics Audit", "title")
    html(
        "Veridi Logistics has seen a rise in negative customer reviews. The CEO believes the estimated delivery "
        "dates given to customers are inaccurate, and wants to know whether the problem is limited to certain "
        "regions or affects the whole country. Each section below covers one user story from the project brief.",
        "dek",
    )
    html(f"Olist e-commerce data, {month_name(orders['purchase_month'].min())} to "
         f"{month_name(orders['purchase_month'].max())}. Prepared by Eileen Blessing Mbong Kabi.", "byline")

    score_by_late = reviewed.groupby("Is_Late")["review_score"].mean()
    regions_in_view = late_rate_by(df, "Region").sort_values("pct_late")
    worst_region = regions_in_view.iloc[-1]
    region_name = (f"Highest regional late rate ({worst_region['Region']})" if len(regions_in_view) > 1
                   else f"Late delivery rate in the {worst_region['Region']}")
    kpis = [
        (f"{len(df):,}", "Delivered orders analysed", ""),
        (f"{df['Is_Late'].mean() * 100:.1f}%", "Late delivery rate", "warn"),
        (f"{score_by_late.get(False, float('nan')):.2f} / {score_by_late.get(True, float('nan')):.2f}",
         "Average review score, on-time / late orders", ""),
        (f"{worst_region['pct_late']:.1f}%", region_name, "warn"),
    ]
    st.markdown('<div class="kpis">' + "".join(
        f'<div><p class="value {cls}">{value}</p><p class="name">{name}</p></div>'
        for value, name, cls in kpis
    ) + "</div>", unsafe_allow_html=True)

# Story 1: The Schema Builder (national)
steps = pipeline.set_index("step")["rows"]
check = checks.set_index("check")["result"]


def table_card(x, y, name, file, rows, columns, note=None):
    """One source table in the join diagram: name, file, row count and the columns used."""
    height = 64 + 22 * len(columns) + (34 if note else 0) + 12
    parts = [f'<rect x="{x}" y="{y}" width="300" height="{height}" rx="10" fill="{MINT}"/>',
             f'<text x="{x + 20}" y="{y + 30}" font-size="17" font-weight="700" fill="{FOREST}">{name}</text>',
             f'<text x="{x + 280}" y="{y + 30}" font-size="14" font-weight="600" fill="{TEXT}" text-anchor="end">'
             f'{rows:,} rows</text>',
             f'<text x="{x + 20}" y="{y + 49}" font-size="12" fill="{MUTED}">{file}</text>']
    for i, (column, is_key) in enumerate(columns):
        parts.append(f'<text x="{x + 20}" y="{y + 76 + 22 * i}" font-size="14" '
                     f'fill="{EMERALD_TEXT if is_key else TEXT}" font-weight="{600 if is_key else 400}">'
                     f'{column}{"  (join key)" if is_key else ""}</text>')
    if note:
        parts.append(f'<text x="{x + 20}" y="{y + 76 + 22 * len(columns) + 14}" font-size="13" font-weight="600" '
                     f'fill="{FOREST}">{note}</text>')
    return "".join(parts), y + height / 2


def connector(y1, y2, label):
    x1, x2 = 300, 640
    return (f'<path d="M {x1} {y1} C {x1 + 170} {y1}, {x2 - 170} {y2}, {x2 - 8} {y2}" fill="none" stroke="{GREY}" '
            f'stroke-width="2" marker-end="url(#arrow)"/>'
            f'<text x="470" y="{(y1 + y2) / 2 - 10}" font-size="13" font-weight="600" fill="{EMERALD_TEXT}" '
            f'text-anchor="middle" stroke="white" stroke-width="5" paint-order="stroke">{label}</text>')


orders_card, orders_mid = table_card(0, 0, "Orders", "olist_orders_dataset.csv", steps["Orders table"],
                                     [("order_id", True), ("customer_id", True), ("order_status, delivery dates", False)])
customers_card, customers_mid = table_card(0, 162, "Customers", "olist_customers_dataset.csv", steps["Customers table"],
                                           [("customer_id", True), ("customer_state, customer_city", False)])
reviews_card, reviews_mid = table_card(0, 302, "Reviews", "olist_order_reviews_dataset.csv",
                                       steps["Reviews table (raw)"], [("order_id", True), ("review_score", False)],
                                       note=f"Latest review per order kept: {steps['Reviews, latest per order']:,} rows")
master_columns = ["order_id, customer_id", "customer_state", "order_status, delivery dates", "review_score"]
master = (f'<rect x="640" y="110" width="360" height="250" rx="12" fill="{FOREST}"/>'
          f'<text x="668" y="152" font-size="20" font-weight="700" fill="white">Master table</text>'
          f'<text x="668" y="174" font-size="13" fill="{ON_DARK}">One row per order</text>'
          f'<text x="668" y="222" font-size="32" font-weight="800" fill="{YELLOW}">{steps["Master table"]:,} rows</text>'
          + "".join(f'<text x="668" y="{262 + 22 * i}" font-size="14" fill="white">{c}</text>'
                    for i, c in enumerate(master_columns)))
diagram = (
    '<svg viewBox="0 0 1000 470" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" '
    'aria-label="Join diagram: orders, customers and reviews joined into the master table">'
    f'<defs><marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
    f'<path d="M 0 0 L 10 5 L 0 10 z" fill="{GREY}"/></marker></defs>'
    + connector(orders_mid, 175, "Base table")
    + connector(customers_mid, 235, "Left join on customer_id")
    + connector(reviews_mid, 295, "Left join on order_id")
    + orders_card + customers_card + reviews_card + master + "</svg>"
)
no_duplicates = check.get("Each order appears once in the master table") == "Yes" and \
    check.get("Master table row count matches the orders table") == "Yes"
with scene("story1-join", "story-1", "Building the master table",
           "Orders, customers and reviews are joined into one master table, so each order's location and "
           "review score sit in the same row. National data.", anchor=True):
    st.markdown(f'<div class="diagram">{diagram}</div>', unsafe_allow_html=True)
    result = (f"{steps['Orders table']:,} orders in, {steps['Master table']:,} rows out: no duplicate rows."
              if no_duplicates else "Row counts do not match: check the joins.")
    st.markdown(
        f'<div class="check"><span class="ms">{"check_circle" if no_duplicates else "error"}</span>'
        f'<span class="what">{result} {check.get("Orders with no review", "0")} orders have no review.</span></div>',
        unsafe_allow_html=True,
    )

# Story 2: The "Real" Delay Calculator
status_order = ["On Time", "Late", "Super Late"]
status_names = {"On Time": "On time", "Late": "Late (1-5 days)", "Super Late": "Super late (6+ days)"}
status_colors = {"On Time": EMERALD, "Late": YELLOW, "Super Late": RED}
status = df["Delivery_Status"].value_counts().reindex(status_order, fill_value=0).rename_axis("status").reset_index(name="orders")
status["pct"] = status["orders"] / status["orders"].sum() * 100
p = status.set_index("status")["pct"]
with scene("story2-status", "story-2", "Orders by delivery status",
           f"{p['On Time']:.1f}% of orders arrived on or before the estimated date, {p['Late']:.1f}% were 1-5 days "
           f"late and {p['Super Late']:.1f}% were more than 5 days late. Days_Difference is the estimated date minus "
           f"the actual delivery date.", anchor=True):
    chart = status.iloc[::-1]
    fig = px.bar(chart, x="pct", y=[f"{status_names[st_]}: {n:,} orders" for st_, n in zip(chart["status"], chart["orders"])],
                 orientation="h", text=chart["pct"].map("{:.1f}%".format))
    fig.update_traces(marker_color=[status_colors[x] for x in chart["status"]],
                      hovertemplate="%{y}<br>Share: %{x:.1f}%<extra></extra>")
    show(hbar(fig, "Share of delivered orders (%)", height=300, max_value=105))
    not_delivered = int(check.get("Orders not delivered (excluded)", "0").replace(",", ""))
    no_date = int(check.get("Delivered orders with no delivery date (excluded)", "0").replace(",", ""))
    html(f"Excluded from the delay analysis: {not_delivered + no_date:,} orders (national data)", "subhead")
    st.markdown(
        f'<div class="check"><span class="ms info">block</span><span class="what">Never delivered '
        f'(canceled, unavailable, still in transit and similar statuses)</span>'
        f'<span class="result">{not_delivered:,}</span></div>'
        f'<div class="check"><span class="ms info">event_busy</span><span class="what">Marked delivered but '
        f'with no delivery date</span><span class="result">{no_date:,}</span></div>',
        unsafe_allow_html=True,
    )

delay = df["Days_Late"]
shown = df[delay.between(-45, 25)]
by_delay = shown.groupby("Days_Late").size().reset_index(name="orders")
by_delay["color"] = [EMERALD if d <= 0 else YELLOW if d <= 5 else RED for d in by_delay["Days_Late"]]
with scene("story2-delay", "story-2", "Delivery delay compared with the estimated date",
           f"The median order arrived {-delay.median():.0f} days before its estimated date. Most estimates are "
           f"generous, and late orders are the small group to the right of the dotted line."):
    fig = go.Figure(go.Bar(x=by_delay["Days_Late"], y=by_delay["orders"], marker_color=by_delay["color"],
                           marker_line_width=0,
                           hovertemplate="Delay: %{x} days<br>Orders: %{y:,}<extra></extra>"))
    fig.add_vline(x=0.5, line_dash="dot", line_color=FOREST, line_width=1.5)
    fig.add_annotation(x=0.5, y=1, yref="paper", text="Estimated date", showarrow=False, xanchor="left",
                       xshift=6, font=dict(color=MUTED, size=13))
    fig = style(fig, height=440)
    fig.update_layout(bargap=0.08)
    fig.update_xaxes(title_text="Delivery delay in days (actual minus estimated; negative = early)", dtick=5)
    fig.update_yaxes(title_text="Orders", showgrid=True, tickformat=",")
    show(fig)

# Story 3: The Geographic Heatmap
by_state = late_rate_by(df, "customer_state")
top_rate = max(22, by_state["pct_late"].max())
ranked = by_state.sort_values("pct_late", ascending=False)
top3 = names([f"{r.customer_state} ({r.pct_late:.1f}%)" for r in ranked.head(3).itertuples()])
with scene("story3-map", "story-3", "Late delivery rate by state",
           f"{top3} have the highest late delivery rates. The late delivery rate is the share of delivered "
           f"orders that arrived after the estimated date.", anchor=True):
    show(state_map(by_state, top_rate))
    html(f'<div class="bar"></div><div class="ticks"><span>0%</span><span>{top_rate / 2:.0f}%</span>'
         f'<span>{top_rate:.0f}%</span></div>Late delivery rate', "key")

by_region = late_rate_by(df, "Region").sort_values("pct_late")
worst_r, best_r = by_region.iloc[-1], by_region.iloc[0]
if len(by_region) > 1:
    finding = (f"The {worst_r['Region']} has the highest late delivery rate at {worst_r['pct_late']:.1f}%, "
               f"{worst_r['pct_late'] / best_r['pct_late']:.1f} times the {best_r['Region']} "
               f"({best_r['pct_late']:.1f}%). The dotted line shows the national rate of {national_late:.1f}%.")
else:
    finding = (f"{worst_r['pct_late']:.1f}% of orders in the {worst_r['Region']} were delivered late. "
               f"The dotted line shows the national rate of {national_late:.1f}%.")
with scene("story3-regions", "story-3", "Late delivery rate by region", finding):
    fig = px.bar(by_region, x="pct_late", y="Region", orientation="h",
                 text=by_region["pct_late"].map("{:.1f}%".format), custom_data=["orders", "late_orders"])
    fig.update_traces(marker_color=[RED if v > national_late else EMERALD for v in by_region["pct_late"]],
                      hovertemplate="%{y}<br>Late delivery rate: %{x:.1f}%<br>"
                                    "Late orders: %{customdata[1]:,} of %{customdata[0]:,}<extra></extra>")
    fig.add_vline(x=national_late, line_dash="dot", line_color=FOREST, line_width=1.5)
    show(hbar(fig, "Late delivery rate (%)", height=120 + 62 * len(by_region)))

by_state = by_state.sort_values("pct_late")
above = int((by_state["pct_late"] > national_late).sum())
small = by_state[by_state["orders"] < 100]
small_note = (" " + names(list(small["customer_state"])) + " have fewer than 100 orders each, so their rates "
              "are less reliable." if len(small) > 1 else f" {small['customer_state'].iloc[0]} has fewer than 100 "
              "orders, so its rate is less reliable." if len(small) == 1 else "")
with scene("story3-states", "story-3", "States ranked by late delivery rate",
           f"{above} of {len(by_state)} states are above the national rate of {national_late:.1f}%, shown by the "
           f"dotted line." + small_note):
    fig = px.bar(by_state, x="pct_late", y="customer_state", orientation="h",
                 text=by_state["pct_late"].map("{:.1f}%".format), custom_data=["orders", "late_orders"])
    fig.update_traces(marker_color=[RED if v > national_late else EMERALD for v in by_state["pct_late"]],
                      hovertemplate="%{y}<br>Late delivery rate: %{x:.1f}%<br>"
                                    "Late orders: %{customdata[1]:,} of %{customdata[0]:,}<extra></extra>")
    fig.add_vline(x=national_late, line_dash="dot", line_color=FOREST, line_width=1.5)
    fig = hbar(fig, "Late delivery rate (%)", height=max(340, 70 + 26 * len(by_state)))
    fig.update_traces(textfont_size=12)
    fig.update_yaxes(tickfont_size=12)
    fig.update_layout(bargap=0.25)
    show(fig)

promise = (
    df.groupby("customer_state")
    .agg(orders=("Is_Late", "size"), promised=("promised_days", "mean"), actual=("actual_days", "mean"),
         pct_late=("Is_Late", "mean"), region=("Region", "first"))
    .reset_index()
)
promise["buffer"] = promise["promised"] - promise["actual"]
promise["pct_late"] = promise["pct_late"] * 100
if len(promise) >= 5:
    r = promise["buffer"].corr(promise["pct_late"])
    by_buffer = promise.sort_values("buffer")
    longest = by_buffer.tail(3).iloc[::-1]
    longest_label = "Remote northern states" if longest["region"].eq("North").all() else "States"
    with scene("story3-buffer", "story-3", "Delivery buffer vs late delivery rate, by state",
               f"{longest_label} {names(longest['customer_state'])} have the longest buffers and "
               f"{'low' if longest['pct_late'].mean() < national_late else 'high'} late rates. "
               f"{names(by_buffer['customer_state'].head(3))} have the shortest buffers and "
               f"{'the highest' if by_buffer.head(3)['pct_late'].mean() > national_late else 'low'} late rates "
               f"(r = {r:.2f})."):
        promise["group"] = promise["pct_late"].gt(national_late).map(
            {True: "Above the national late rate", False: "At or below the national late rate"})
        fig = px.scatter(promise, x="buffer", y="pct_late", size="orders", text="customer_state", color="group",
                         color_discrete_map={"Above the national late rate": RED,
                                             "At or below the national late rate": EMERALD}, size_max=48,
                         custom_data=["promised", "actual", "orders"])
        fig.update_traces(textposition="top center", textfont_size=12, marker_opacity=0.7, marker_line_width=0,
                          hovertemplate="%{text}<br>Late delivery rate: %{y:.1f}%<br>Buffer: %{x:.1f} days"
                                        "<br>Estimated: %{customdata[0]:.1f} days, actual: %{customdata[1]:.1f} days"
                                        "<br>Orders: %{customdata[2]:,}<extra></extra>")
        fig = style(fig, height=540)
        fig.update_xaxes(title_text="Delivery buffer: average estimated minus actual delivery days", showgrid=True)
        fig.update_yaxes(title_text="Late delivery rate (%)", ticksuffix="%", showgrid=True)
        fig.update_layout(showlegend=True, legend=dict(orientation="h", y=1.06, x=0, title_text="", font_size=14))
        show(fig)

# Story 4: The Sentiment Correlation
scores = reviewed.groupby("Delivery_Status")["review_score"].agg(["mean", "size"]).reindex(status_order).dropna()
s = scores["mean"]
if {"On Time", "Super Late"}.issubset(s.index):
    finding = (f"On-time orders average {s['On Time']:.2f} stars, late orders {s.get('Late', float('nan')):.2f} "
               f"and super late orders {s['Super Late']:.2f}."
               + (" Each step of delay costs more than a star." if "Late" in s.index
                  and s["On Time"] - s["Late"] > 1 and s["Late"] - s["Super Late"] > 1 else ""))
else:
    finding = "Average review score for each delivery status."
with scene("story4-status", "story-4", "Average review score: on-time vs late orders", finding, anchor=True):
    fig = go.Figure(go.Bar(
        x=[status_names[i] for i in scores.index], y=scores["mean"], text=scores["mean"].map("{:.2f}".format),
        customdata=scores[["size"]], marker_color=[status_colors[i] for i in scores.index], marker_line_width=0,
        textposition="outside", textfont_size=15, cliponaxis=False,
        hovertemplate="%{x}<br>Average score: %{y:.2f}<br>Reviewed orders: %{customdata[0]:,}<extra></extra>",
    ))
    fig = style(fig, height=420)
    fig.update_layout(bargap=0.45)
    fig.update_xaxes(tickfont=dict(size=14, color=TEXT))
    fig.update_yaxes(title_text="Average review score (1-5)", range=[0, 5.3], dtick=1, showgrid=True)
    show(fig)

by_day = reviewed.groupby("Days_Late").agg(orders=("review_score", "size"), avg_score=("review_score", "mean")).reset_index()
by_day = by_day[by_day["Days_Late"].between(-20, 20) & (by_day["orders"] >= 30)]
day = by_day.set_index("Days_Late")["avg_score"]
if {0, 7}.issubset(day.index):
    early_avg = by_day.loc[by_day["Days_Late"] < 0, "avg_score"].mean()
    finding = (f"The average score drops from {day[0]:.2f} on the estimated date to {day[7]:.2f} at 7 days late. "
               f"Orders that arrive early stay at about {early_avg:.1f} stars.")
else:
    finding = "Average review score for each day of delay."
with scene("story4-delay", "story-4", "Delivery delay (days) vs average review score", finding):
    fig = go.Figure()
    for part, color in [(by_day[by_day["Days_Late"] <= 0], EMERALD), (by_day[by_day["Days_Late"] >= 0], RED)]:
        fig.add_trace(go.Scatter(
            x=part["Days_Late"], y=part["avg_score"], mode="lines+markers", customdata=part[["orders"]],
            line=dict(color=color, width=3), marker=dict(size=7, color=color),
            hovertemplate="Delay: %{x} days<br>Average score: %{y:.2f}<br>Reviews: %{customdata[0]:,}<extra></extra>",
        ))
    fig.add_vline(x=0, line_dash="dot", line_color=FOREST, line_width=1.5)
    fig.add_annotation(x=0, y=5.1, text="Estimated date", showarrow=False, yanchor="bottom",
                       font=dict(color=MUTED, size=13))
    fig = style(fig, height=460)
    fig.update_layout(margin=dict(t=30))
    fig.update_xaxes(title_text="Delivery delay in days (negative = early)", showgrid=True, dtick=5)
    fig.update_yaxes(title_text="Average review score (1-5)", range=[1, 5.1], showgrid=True, dtick=1)
    show(fig)

share_orders = reviewed["Is_Late"].mean() * 100
share_bad = reviewed.loc[reviewed["Is_Low_Score"] == 1, "Is_Late"].mean() * 100
with scene("story4-share", "story-4", "Share of late orders: all reviews vs 1-2 star reviews",
           f"Late orders are {share_orders:.1f}% of reviewed orders and {share_bad:.1f}% of 1-2 star reviews. "
           f"They appear in bad reviews about {share_bad / share_orders:.0f} times more often than their share "
           f"of orders."):
    shares = pd.DataFrame({"group": ["All reviewed orders", "1-2 star reviews"], "share": [share_orders, share_bad]})
    fig = px.bar(shares.iloc[::-1], x="share", y="group", orientation="h",
                 text=shares.iloc[::-1]["share"].map("{:.1f}%".format))
    fig.update_traces(marker_color=[RED, GREY], hovertemplate="%{y}<br>Late orders: %{x:.1f}%<extra></extra>")
    show(hbar(fig, "Late orders as a share of the group (%)", height=260, max_value=100))

monthly = (
    reviewed.groupby("purchase_month")
    .agg(orders=("review_score", "size"), late=("Is_Late", "mean"), low=("Is_Low_Score", "mean"))
    .reset_index()
)
monthly = monthly[monthly["orders"] >= 100]
if len(monthly) >= 3:
    peak_late = monthly.loc[monthly["late"].idxmax()]
    peak_low = monthly.loc[monthly["low"].idxmax()]
    with scene("story4-monthly", "story-4", "Monthly late delivery rate and 1-2 star review rate",
               (f"Both rates peaked in {month_name(peak_late['purchase_month'])}: "
                f"{peak_late['late'] * 100:.1f}% late and {peak_late['low'] * 100:.1f}% 1-2 star reviews. "
                f"The yellow bands mark November 2017 (Black Friday) and February-March 2018, when both rose together."
                if peak_late["purchase_month"] == peak_low["purchase_month"] else
                f"The late delivery rate peaked in {month_name(peak_late['purchase_month'])} "
                f"({peak_late['late'] * 100:.1f}%) and the 1-2 star rate in "
                f"{month_name(peak_low['purchase_month'])} ({peak_low['low'] * 100:.1f}%).")):
        monthly["month"] = pd.PeriodIndex(monthly["purchase_month"], freq="M").to_timestamp()
        fig = go.Figure()
        for column, name, color in [("low", "1-2 star review rate", FOREST), ("late", "Late delivery rate", RED)]:
            fig.add_trace(go.Scatter(
                x=monthly["month"], y=monthly[column] * 100, name=name, mode="lines+markers",
                line=dict(color=color, width=3), marker=dict(size=6, color=color),
                hovertemplate="%{x|%B %Y}<br>" + name + ": %{y:.1f}%<extra></extra>",
            ))
        for start, end, label in [("2017-10-15", "2017-11-15", "Nov 2017"), ("2018-01-15", "2018-03-15", "Feb-Mar 2018")]:
            fig.add_vrect(x0=start, x1=end, fillcolor=YELLOW, opacity=0.2, line_width=0,
                          annotation_text=label, annotation_position="top", annotation_font_color=MUTED)
        fig = style(fig, height=470)
        fig.update_layout(margin=dict(t=30), showlegend=True, legend=dict(orientation="h", y=1.12, x=0, font_size=14))
        fig.update_xaxes(title_text="Purchase month", dtick="M3", tickformat="%b %Y")
        fig.update_yaxes(title_text="Share of reviewed orders (%)", ticksuffix="%", showgrid=True, rangemode="tozero")
        show(fig)

# Bonus: The Translation Challenge (national)
national_score = all_reviewed["review_score"].mean()
cat = categories.set_index("category")
nat_states = late_rate_by(orders, "customer_state")["pct_late"]
compare = ""
if {"Office furniture", "Electronics"}.issubset(cat.index):
    lowest = categories.sort_values("avg_score").iloc[0]
    compare = (f"Office furniture ({cat.loc['Office furniture', 'pct_late']:.1f}% late) and electronics "
               f"({cat.loc['Electronics', 'pct_late']:.1f}%) have similar late delivery rates, and "
               f"{lowest['category'].lower()} has the lowest average score ({lowest['avg_score']:.2f}). ")
with scene("bonus-categories", "bonus", "Product categories in English: late delivery rate and review score",
           f"{compare}Category names are translated from Portuguese, and only categories with 300+ orders are "
           f"shown (national data).",
           anchor=True):
    metric = st.segmented_control(
        "Compare categories by", ["Late delivery rate", "Average review score"],
        default="Late delivery rate", key="category_metric",
    ) or "Late delivery rate"
    if metric == "Late delivery rate":
        chart = categories.sort_values("pct_late")
        fig = px.bar(chart, x="pct_late", y="category", orientation="h", text=chart["pct_late"].map("{:.1f}%".format),
                     custom_data=["orders", "avg_score"])
        fig.update_traces(marker_color=[RED if v > national_late else EMERALD for v in chart["pct_late"]])
        fig.add_vline(x=national_late, line_dash="dot", line_color=FOREST, line_width=1.5)
        fig = hbar(fig, "Late delivery rate (%)  Dotted line = national rate", height=80 + 26 * len(chart))
    else:
        chart = categories.sort_values("avg_score", ascending=False)
        fig = px.bar(chart, x="avg_score", y="category", orientation="h", text=chart["avg_score"].map("{:.2f}".format),
                     custom_data=["orders", "pct_late"])
        fig.update_traces(marker_color=[RED if v < national_score else EMERALD for v in chart["avg_score"]])
        fig.add_vline(x=national_score, line_dash="dot", line_color=FOREST, line_width=1.5)
        fig = hbar(fig, "Average review score (1-5)  Dotted line = national average", height=80 + 26 * len(chart),
                   max_value=5, suffix="")
    if metric == "Late delivery rate":
        fig.update_traces(hovertemplate="%{y}<br>Late delivery rate: %{x:.1f}%<br>Average score: %{customdata[1]:.2f}"
                                        "<br>Orders: %{customdata[0]:,}<extra></extra>")
    else:
        fig.update_traces(hovertemplate="%{y}<br>Average score: %{x:.2f}<br>Late delivery rate: %{customdata[1]:.1f}%"
                                        "<br>Orders: %{customdata[0]:,}<extra></extra>")
    fig.update_traces(textfont_size=12)
    fig.update_yaxes(tickfont_size=12)
    fig.update_layout(bargap=0.25)
    show(fig)

# Candidate's Choice: why on-time orders still get bad reviews
labels = {("On Time", "One seller"): "On time, single seller", ("On Time", "Several sellers"): "On time, multiple sellers"}
reviewed["group"] = [
    labels.get((st_, t), "Late (1-5 days)" if st_ == "Late" else "Super late (6+ days)")
    for st_, t in zip(reviewed["Delivery_Status"], reviewed["Seller_Type"])
]
groups = (
    reviewed.groupby("group").agg(orders=("Is_Low_Score", "size"), pct_low=("Is_Low_Score", "mean"))
    .reset_index().sort_values("pct_low")
)
groups["pct_low"] = groups["pct_low"] * 100
g = groups.set_index("group")["pct_low"]
if {"On time, multiple sellers", "On time, single seller"}.issubset(g.index):
    finding = (f"On-time orders from multiple sellers get a 1-2 star review {g['On time, multiple sellers']:.1f}% "
               f"of the time, compared with {g['On time, single seller']:.1f}% for single-seller orders. These "
               f"orders arrive in separate packages, so part of the order can still be missing on the delivery date.")
else:
    finding = "Share of orders in each group that received a 1-2 star review."
with scene("choice-sellers", "choice", "1-2 star review rate by delivery status and number of sellers",
           finding, anchor=True):
    colors = {"On time, single seller": GREY, "Late (1-5 days)": YELLOW,
              "On time, multiple sellers": RED, "Super late (6+ days)": DEEP_RED}
    fig = px.bar(groups, x="pct_low", y="group", orientation="h", text=groups["pct_low"].map("{:.1f}%".format),
                 custom_data=["orders"])
    fig.update_traces(marker_color=[colors[x] for x in groups["group"]],
                      hovertemplate="%{y}<br>1-2 star review rate: %{x:.1f}%<br>Orders: %{customdata[0]:,}<extra></extra>")
    show(hbar(fig, "Orders with a 1-2 star review (%)", height=120 + 66 * len(groups), max_value=100))

topics = complaints.sort_values("pct_of_bad_comments")
top_topic = topics.iloc[-1]
with scene("choice-topics", "choice", "Topics in 1-2 star review comments",
           f"{top_topic['topic']} is the most common topic, in {top_topic['pct_of_bad_comments']:.0f}% of 1-2 star "
           f"comments. Topics were found with Portuguese keywords, and a comment can mention more than one "
           f"(national data)."):
    fig = px.bar(topics, x="pct_of_bad_comments", y="topic", orientation="h",
                 text=topics["pct_of_bad_comments"].map("{:.0f}%".format))
    fig.update_traces(marker_color=[RED if t == top_topic["topic"] else FOREST for t in topics["topic"]],
                      hovertemplate="%{y}<br>Share of comments: %{x:.1f}%<extra></extra>")
    show(hbar(fig, "1-2 star comments mentioning the topic (%)", height=120 + 60 * len(topics),
              max_value=topics["pct_of_bad_comments"].max() * 1.2))

# Key findings (national figures, so they stay the same whatever the filter)
nat_region = late_rate_by(orders, "Region").set_index("Region")["pct_late"]
nat_buffer = (orders.groupby("customer_state")[["promised_days", "actual_days"]].mean()
              .assign(buffer=lambda t: t["promised_days"] - t["actual_days"]).sort_values("buffer"))
nat_score = all_reviewed.groupby("Is_Late")["review_score"].mean()
nat_share_orders = all_reviewed["Is_Late"].mean() * 100
nat_share_bad = all_reviewed.loc[all_reviewed["Is_Low_Score"] == 1, "Is_Late"].mean() * 100
nat_on_time = all_reviewed[all_reviewed["Delivery_Status"] == "On Time"]
nat_sellers = nat_on_time.groupby("Seller_Type")["Is_Low_Score"].mean() * 100

findings = [
    (f"{nat_region['Northeast']:.1f}%", RED,
     f"of Northeast orders were delivered late, against {national_late:.1f}% nationally. "
     f"{names(nat_buffer.index[:3])} have the shortest delivery buffers."),
    (f"{-orders['Days_Late'].median():.0f} days", EMERALD,
     "is how early the median order arrives before its estimated date, so most estimates are generous."),
    (f"{nat_score[False]:.2f} / {nat_score[True]:.2f}", FOREST,
     "is the average review score for on-time / late orders."),
    (f"{nat_share_bad:.1f}%", RED,
     f"of 1-2 star reviews are for late orders, which are {nat_share_orders:.1f}% of reviewed orders."),
    (f"{nat_sellers['Several sellers']:.1f}%", RED,
     f"of on-time orders from multiple sellers get a 1-2 star review, against "
     f"{nat_sellers['One seller']:.1f}% for single-seller orders."),
]
with scene("findings", "conclusion", "Key findings",
           "All delivered orders, national data.", anchor=True):
    st.markdown("".join(
        f'<div class="finding"><span class="num" style="color:{color}">{num}</span><p class="txt">{txt}</p></div>'
        for num, color, txt in findings
    ), unsafe_allow_html=True)

# Recommendations
with st.container(key="scene-recommendations"):
    st.markdown('<div id="recommendations" class="anchor"></div>', unsafe_allow_html=True)
    icon, text = LABELS["recommendations"]
    html(f'<span class="ms">{icon}</span>{text}', "label")
    html("Recommendations for Veridi Logistics", "headline")
    recs = [
        ("event_upcoming", "Extend estimated delivery dates for Northeast states",
         f"{names(nat_buffer.index[:3])} have the shortest delivery buffers and the highest late rates. Add days "
         f"to their estimates and review carriers on these routes.", "Story 3"),
        ("local_shipping", "Plan carrier capacity before peak periods",
         "Late deliveries and 1-2 star reviews rose together in November 2017 and February-March 2018. Add "
         "carrier capacity and extra days to estimates before Black Friday and other peaks.", "Story 4"),
        ("package_2", "Track multi-seller orders as one delivery",
         "Give each package its own estimated date and mark the order delivered only when all packages "
         "arrive.", "Candidate's Choice"),
        ("storefront", "Follow up with sellers who get repeated complaints",
         "Refunds, missing items and wrong items are the main complaints on orders that arrived on time. "
         "Flag sellers who get these complaints repeatedly.",
         "Candidate's Choice"),
    ]
    st.markdown('<div class="recs">' + "".join(
        f'<div><span class="ms">{icon_name}</span><p class="what">{what}</p><p class="why">{why}</p>'
        f'<p class="source">Based on {source}</p></div>'
        for icon_name, what, why, source in recs
    ) + "</div>", unsafe_allow_html=True)

# Methodology
st.markdown(
    f"""<div class="about">
<p><b>Methodology.</b> Source: Olist Brazilian e-commerce dataset. The analysis uses orders with status
"delivered" and a customer delivery date ({len(orders):,} orders). Days_Difference = estimated delivery date minus
actual delivery date; delivery delay is the same value with the sign reversed. On time: delivered on or before the
estimated date. Late: 1-5 days after. Super late: more than 5 days after. Late delivery rate includes late and super
late orders. Review figures use each order's most recent review. The delay histogram shows orders from 45 days
early to 25 days late. Days with fewer than 30 reviews and months with fewer than 100 reviews are left out of the
score and monthly charts. Results show associations, not proven causes. <a href="{REPO_URL}">Notebook and code on GitHub</a>.</p>
</div>""",
    unsafe_allow_html=True,
)
