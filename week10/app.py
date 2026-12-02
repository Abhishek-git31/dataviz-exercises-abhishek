import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# Page configuration, title and data source
st.set_page_config(page_title="CO2 Emissions Dashboard", page_icon="🌱", layout="wide")
st.title("🌱 CO2 Emissions Explorer")
st.caption("Source: [Our World in Data — CO₂ emissions](https://ourworldindata.org/co2-emissions)")


# Data Ingestion, cached so the csv is not read again on every click
# path is next to app.py so it works locally and on Streamlit Cloud
@st.cache_data
def load_data():
    df = pd.read_csv(Path(__file__).parent / "data" / "co2_emissions.csv")
    return df

df = load_data()

# Sidebar filters: region -> countries (chained), year range, metric
with st.sidebar:
    st.header("Filters")
    regions = ["All regions"] + sorted(df["Region"].unique())
    selected_region = st.selectbox("Region", regions)

    if selected_region == "All regions":
        country_options = sorted(df["Country"].unique())
    else:
        country_options = sorted(df[df["Region"] == selected_region]["Country"].unique())

    selected_countries = st.multiselect("Countries", country_options, default=country_options[:3])

    year_range = st.slider("Year range", int(df["Year"].min()), int(df["Year"].max()), (2000, 2022))

    st.divider()
    metric = st.radio("Metric", ["Total CO2 (Mt)", "CO2 per capita"])

# stop if no country is selected, so we never show empty charts
if not selected_countries:
    st.warning("Select at least one country.")
    st.stop()

filtered = df[df["Country"].isin(selected_countries) & df["Year"].between(year_range[0], year_range[1])]

y_col = "CO2_Mt" if metric == "Total CO2 (Mt)" else "CO2_per_capita"
y_label = "CO2 Emissions (Mt)" if y_col == "CO2_Mt" else "CO2 per Capita"

st.caption(f"Showing {len(selected_countries)} of {df['Country'].nunique()} countries | {selected_region} | "
           f"{year_range[0]}–{year_range[1]} | {metric}")

# KPI row (always total CO2 in Mt)
first_year = filtered["Year"].min()
last_year = filtered["Year"].max()
first_total = filtered[filtered["Year"] == first_year]["CO2_Mt"].sum()
last_total = filtered[filtered["Year"] == last_year]["CO2_Mt"].sum()
pct_change = (last_total - first_total) / first_total * 100

last_data = filtered[filtered["Year"] == last_year]
top_country = last_data.loc[last_data["CO2_Mt"].idxmax()]

k1, k2, k3 = st.columns(3)
k1.metric(f"Total CO2 in {last_year}", f"{last_total:,.0f} Mt")
k2.metric(f"Change {first_year}–{last_year}", f"{pct_change:+.1f}%")
k3.metric(f"Highest emitter in {last_year}", top_country["Country"], f"{top_country['CO2_Mt']:,.0f} Mt", delta_color="off")

st.divider()

# Charts: trend over time + ranking in the last year
col1, col2 = st.columns(2)
with col1:
    fig1 = px.line(filtered, x="Year", y=y_col, color="Country", labels={y_col: y_label},
                   title=f"{metric} over time", template="plotly_white",
                   color_discrete_sequence=px.colors.qualitative.Safe)
    fig1.update_layout(font=dict(family="Arial"), xaxis_title="")
    st.plotly_chart(fig1, width="stretch")

with col2:
    latest = last_data.sort_values(y_col)
    fig2 = px.bar(latest, x=y_col, y="Country", orientation="h", labels={y_col: y_label},
                  title=f"{last_year} ranking", template="plotly_white",
                  color_discrete_sequence=["#2E75B6"])
    fig2.update_layout(font=dict(family="Arial"), xaxis=dict(range=[0, latest[y_col].max() * 1.15]))
    fig2.update_traces(marker_line_width=0)
    st.plotly_chart(fig2, width="stretch")
