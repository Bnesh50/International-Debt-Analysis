import streamlit as st
import pandas as pd
import plotly.express as px
import mysql.connector

st.set_page_config(page_title="International Debt Analysis", layout="wide")

# Helper function using cursor.execute() so Pandas throws zero warnings
@st.cache_data(ttl=600)
def run_query(query):
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        database="international_debt_db"
    )
    cursor = conn.cursor(dictionary=True)
    cursor.execute(query)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return pd.DataFrame(rows)

st.title("🌍 International Debt Analysis Dashboard (2000–2032)")
st.markdown("End-to-End Data Analytics Pipeline powered by **Python, MySQL, Plotly & Streamlit**")

# Load filter options from MySQL
regions_df = run_query("SELECT DISTINCT region FROM countries WHERE region IS NOT NULL ORDER BY region")
income_df = run_query("SELECT DISTINCT income_group FROM countries WHERE income_group IS NOT NULL ORDER BY income_group")
indicators_df = run_query("SELECT indicator_code, indicator_name FROM indicators ORDER BY indicator_name")

region_options = regions_df["region"].dropna().astype(str).tolist()
income_options = income_df["income_group"].dropna().astype(str).tolist()

# Sidebar Filters
st.sidebar.header("Dashboard Filters")
selected_regions = st.sidebar.multiselect(
    "Select Region(s)",
    options=region_options,
    default=region_options
)
selected_incomes = st.sidebar.multiselect(
    "Select Income Group(s)",
    options=income_options,
    default=income_options
)
year_range = st.sidebar.slider("Select Year Range", 2000, 2032, (2010, 2024))

if not selected_regions or not selected_incomes:
    st.warning("Please select at least one Region and Income Group from the sidebar.")
    st.stop()

regions_str = "', '".join(selected_regions)
incomes_str = "', '".join(selected_incomes)

# Fetch Filtered Data from MySQL
summary_query = f"""
    SELECT 
        c.country_name,
        c.region,
        c.income_group,
        d.year,
        SUM(d.debt_value) AS total_debt
    FROM debt_data d
    JOIN countries c ON d.country_code = c.country_code
    WHERE c.region IN ('{regions_str}')
      AND (c.income_group IN ('{incomes_str}') OR c.income_group IS NULL)
      AND d.year BETWEEN {year_range[0]} AND {year_range[1]}
    GROUP BY c.country_name, c.region, c.income_group, d.year
"""
df_filtered = run_query(summary_query)
df_filtered["total_debt"] = pd.to_numeric(df_filtered["total_debt"])

# Top KPI Cards
col1, col2, col3, col4 = st.columns(4)
total_debt_trillions = df_filtered["total_debt"].sum() / 1e12
num_countries = df_filtered["country_name"].nunique()
top_country = (
    df_filtered.groupby("country_name")["total_debt"].sum().idxmax()
    if not df_filtered.empty else "N/A"
)
avg_country_debt_billions = (
    df_filtered.groupby("country_name")["total_debt"].sum().mean() / 1e9
    if not df_filtered.empty else 0
)

col1.metric("Total Debt Volume", f"${total_debt_trillions:,.2f} T")
col2.metric("Countries Analyzed", f"{num_countries}")
col3.metric("Highest Debt Country", top_country)
col4.metric("Avg Debt per Country", f"${avg_country_debt_billions:,.2f} B")

st.divider()

# Row 1: Top 10 Countries Bar Chart & Regional Pie Chart
left_col, right_col = st.columns(2)

with left_col:
    st.subheader("Top 10 Countries by Cumulative Debt")
    top_countries = (
        df_filtered.groupby("country_name", as_index=False)["total_debt"]
        .sum()
        .sort_values("total_debt", ascending=False)
        .head(10)
    )
    fig_bar = px.bar(
        top_countries,
        x="total_debt",
        y="country_name",
        orientation="h",
        color="total_debt",
        color_continuous_scale="Blues",
        labels={"total_debt": "Total Debt (US$)", "country_name": "Country"}
    )
    fig_bar.update_layout(yaxis=dict(autorange="reversed"), showlegend=False)
    st.plotly_chart(fig_bar, width="stretch")

with right_col:
    st.subheader("Debt Distribution by Region")
    region_summary = df_filtered.groupby("region", as_index=False)["total_debt"].sum()
    fig_pie = px.pie(
        region_summary,
        names="region",
        values="total_debt",
        hole=0.4
    )
    st.plotly_chart(fig_pie, width="stretch")

# Row 2: Yearly Debt Trend Line Chart
st.subheader("Yearly Debt Trend by Region")
yearly_df = df_filtered.groupby(["year", "region"], as_index=False)["total_debt"].sum()
fig_line = px.line(
    yearly_df,
    x="year",
    y="total_debt",
    color="region",
    markers=True,
    labels={"year": "Year", "total_debt": "Total Debt (US$)", "region": "Region"}
)
st.plotly_chart(fig_line, width="stretch")

# Row 3: Indicator-Specific Deep Dive
st.divider()
st.subheader("🔍 Indicator-Specific Country Comparison")
selected_indicator = st.selectbox(
    "Choose a Debt Indicator",
    options=indicators_df["indicator_name"].tolist()
)
ind_code = indicators_df.loc[
    indicators_df["indicator_name"] == selected_indicator, "indicator_code"
].values[0]

ind_query = f"""
    SELECT c.country_name, c.region, SUM(d.debt_value) AS indicator_total
    FROM debt_data d
    JOIN countries c ON d.country_code = c.country_code
    WHERE d.indicator_code = '{ind_code}'
      AND c.region IN ('{regions_str}')
      AND (c.income_group IN ('{incomes_str}') OR c.income_group IS NULL)
      AND d.year BETWEEN {year_range[0]} AND {year_range[1]}
    GROUP BY c.country_name, c.region
    ORDER BY indicator_total DESC
    LIMIT 15
"""
df_ind = run_query(ind_query)
df_ind["indicator_total"] = pd.to_numeric(df_ind["indicator_total"])
fig_ind = px.bar(
    df_ind,
    x="country_name",
    y="indicator_total",
    color="region",
    title=f"Top 15 Countries — {selected_indicator}",
    labels={"country_name": "Country", "indicator_total": "Total (US$)"}
)
st.plotly_chart(fig_ind, width="stretch")