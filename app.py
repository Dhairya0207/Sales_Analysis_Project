
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(layout="wide")

st.title("Advanced Sales Dashboard")

@st.cache_data
def load_data():
    df = pd.read_csv("cleaned_sales_data.csv")
    df["Order Date"] = pd.to_datetime(df["Order Date"])
    return df

df = load_data()

# Sidebar
st.sidebar.header("Filters")

date_range = st.sidebar.date_input("Date Range", [])

region = st.sidebar.multiselect("Region", df["Region"].unique())
category = st.sidebar.multiselect("Category", df["Category"].unique())

filtered_df = df.copy()

if len(date_range) == 2:
    filtered_df = filtered_df[
        (filtered_df["Order Date"] >= pd.to_datetime(date_range[0])) &
        (filtered_df["Order Date"] <= pd.to_datetime(date_range[1]))
    ]

if region:
    filtered_df = filtered_df[filtered_df["Region"].isin(region)]

if category:
    filtered_df = filtered_df[filtered_df["Category"].isin(category)]

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["Overview", "Profit", "Customers", "Forecast"])

# Overview
with tab1:
    col1, col2 = st.columns(2)
    col1.metric("Sales", int(filtered_df["Sales"].sum()))
    col2.metric("Profit", int(filtered_df["Profit"].sum()))

    st.plotly_chart(px.bar(
        filtered_df.groupby("Region")["Sales"].sum().reset_index(),
        x="Region", y="Sales"
    ), use_container_width=True)

# Profit Analysis
with tab2:
    st.plotly_chart(px.scatter(filtered_df, x="Sales", y="Profit", color="Category"))
    
    st.plotly_chart(px.bar(
        filtered_df.groupby("Category")["Profit"].sum().reset_index(),
        x="Category", y="Profit"
    ), use_container_width=True)

# Customers
with tab3:
    rfm = pd.read_csv("rfm_data.csv")
    st.plotly_chart(px.scatter(rfm, x="Frequency", y="Monetary", color="Churn"))

# Forecast
with tab4:
    forecast = pd.read_csv("forecast.csv")
    st.plotly_chart(px.line(forecast, x="ds", y="yhat"))

# Drill Down
st.subheader("Drill Down")

region_select = st.selectbox("Select Region", df["Region"].unique())

drill = df[df["Region"] == region_select]

st.plotly_chart(px.bar(
    drill.groupby("Sub-Category")["Sales"].sum().reset_index(),
    x="Sub-Category", y="Sales"
), use_container_width=True)
