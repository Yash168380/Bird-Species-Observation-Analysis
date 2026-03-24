import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
import os

# -------------------------------
# PAGE CONFIG
# -------------------------------
st.set_page_config(page_title="Bird Dashboard", layout="wide")
st.title("🐦 Bird Species Observation Dashboard")

# -------------------------------
# LOAD DATA
# -------------------------------
file_path = "notebook/cleaned_bird_data.csv"

if not os.path.exists(file_path):
    st.error("❌ Data file not found. Check path!")
    st.stop()

df = pd.read_csv(file_path)

# Convert Date safely
df["Date"] = pd.to_datetime(df["Date"], errors='coerce')

# -------------------------------
# SIDEBAR FILTERS
# -------------------------------
st.sidebar.header("🔍 Filters")

# Habitat
habitat = st.sidebar.multiselect(
    "Select Habitat",
    options=df["Habitat"].dropna().unique(),
    default=df["Habitat"].dropna().unique()
)

# Species
species = st.sidebar.multiselect(
    "Select Species",
    options=df["Common_Name"].dropna().unique()
)

# Date Range
date_range = st.sidebar.date_input("Select Date Range", [])

# -------------------------------
# APPLY FILTERS
# -------------------------------
filtered_df = df.copy()

if habitat:
    filtered_df = filtered_df[filtered_df["Habitat"].isin(habitat)]

if species:
    filtered_df = filtered_df[filtered_df["Common_Name"].isin(species)]

if len(date_range) == 2:
    start_date = pd.to_datetime(date_range[0])
    end_date = pd.to_datetime(date_range[1])
    filtered_df = filtered_df[
        (filtered_df["Date"] >= start_date) &
        (filtered_df["Date"] <= end_date)
    ]

# -------------------------------
# EMPTY DATA CHECK
# -------------------------------
if filtered_df.empty:
    st.warning("⚠️ No data available for selected filters. Try different filters.")
    st.stop()

# -------------------------------
# KPI METRICS
# -------------------------------
st.subheader("📊 Key Metrics")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Records", filtered_df.shape[0])
col2.metric("Total Species", filtered_df["Common_Name"].nunique())
col3.metric("Avg Temp", round(filtered_df["Temperature"].mean(), 2))
col4.metric("Avg Humidity", round(filtered_df["Humidity"].mean(), 2))

# -------------------------------
# TABS
# -------------------------------
tab1, tab2, tab3 = st.tabs(["📊 Overview", "📈 Analysis", "📄 Data"])

# -------------------------------
# TAB 1: OVERVIEW
# -------------------------------
with tab1:
    st.subheader("Habitat Distribution")

    fig = px.histogram(filtered_df, x="Habitat", color="Habitat")
    st.plotly_chart(fig)

    st.subheader("Top 10 Bird Species")

    top_species = filtered_df["Common_Name"].value_counts().head(10)

    fig2, ax = plt.subplots()
    top_species.plot(kind='bar', ax=ax)
    plt.xticks(rotation=45)

    st.pyplot(fig2)

# -------------------------------
# TAB 2: ANALYSIS
# -------------------------------
with tab2:
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Monthly Trend")

        month_data = filtered_df.groupby("Month")["Common_Name"].count()

        fig3, ax3 = plt.subplots()
        month_data.plot(ax=ax3)

        st.pyplot(fig3)

    with col2:
        st.subheader("Temperature vs Bird Count")

        fig4 = px.scatter(
            filtered_df,
            x="Temperature",
            y="Initial_Three_Min_Cnt",
            color="Habitat"
        )

        st.plotly_chart(fig4)

# -------------------------------
# TAB 3: DATA
# -------------------------------
with tab3:
    st.subheader("Filtered Data")

    st.dataframe(filtered_df)

    # Download button
    csv = filtered_df.to_csv(index=False).encode('utf-8')

    st.download_button(
        "⬇️ Download Data",
        data=csv,
        file_name="filtered_data.csv",
        mime="text/csv"
    )