import streamlit as st
import pandas as pd
import plotly.express as px

from database import (
    create_table,
    insert_production,
    get_production,
    insert_quality_rejection,
    get_quality_rejections,
    insert_maintenance,
    get_maintenance
)

from prediction import train_model, predict_risk


# Page Configuration
st.set_page_config(
    page_title="Production Management System",
    page_icon="🏭",
    layout="wide"
)


# Create Database Tables
create_table()


# Retrieve Data
df = get_production()
quality_df = get_quality_rejections()
maintenance_df = get_maintenance()


# Top Navigation Bar
if "page" not in st.session_state:
    st.session_state.page = "Home"

st.markdown("""
<style>
div.stButton > button {
    width: 100%;
    border-radius: 8px;
    height: 45px;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)

nav1, nav2, nav3, nav4, nav5 = st.columns(5)

with nav1:
    if st.button("🏠 Home"):
        st.session_state.page = "Home"
        st.rerun()

with nav2:
    if st.button("🏭 Production"):
        st.session_state.page = "Production"
        st.rerun()

with nav3:
    if st.button("🔍 Quality"):
        st.session_state.page = "Quality"
        st.rerun()

with nav4:
    if st.button("🔧 Maintenance"):
        st.session_state.page = "Maintenance"
        st.rerun()

with nav5:
    if st.button("🤖 ML Prediction"):
        st.session_state.page = "ML Prediction"
        st.rerun()

st.divider()


# HOME PAGE
if st.session_state.page == "Home":

    st.title("🏭 Production Management System")
    st.markdown("Welcome to the Production Management Dashboard.")

    st.divider()

    st.subheader("Overall Production Summary")

    if not df.empty:

        total_production = df["total_produced"].sum()
        total_rejection = df["rejected"].sum()
        accepted = total_production - total_rejection

        rejection_percentage = (
            total_rejection / total_production * 100
            if total_production > 0 else 0
        )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Production", f"{total_production:,}")
        col2.metric("Total Rejections", f"{total_rejection:,}")
        col3.metric("Accepted Pieces", f"{accepted:,}")
        col4.metric("Rejection Rate", f"{rejection_percentage:.2f}%")

        st.divider()

        st.subheader("Daily Production Overview")

        daily_data = df.groupby("date", as_index=False).agg(
            Production=("total_produced", "sum"),
            Rejections=("rejected", "sum")
        )

        fig = px.line(
            daily_data,
            x="date",
            y="Production",
            markers=True,
            title="Daily Production Trend"
        )

        st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("No production records available yet.")

    st.divider()

    st.subheader("System Modules")

    col1, col2 = st.columns(2)

    with col1:
        st.info("🏭 Production Tracking\n\nMonitor daily production.")

        st.info("🔍 Quality Analysis\n\nAnalyse rejection reasons.")

    with col2:
        st.info("🔧 Maintenance Tracker\n\nMonitor machine servicing.")

        st.info("🤖 ML Prediction\n\nPredict production rejection risk.")


# PRODUCTION PAGE
elif st.session_state.page == "Production":

    st.title("🏭 Production Management")
    st.markdown("Enter and monitor daily production details.")

    st.divider()

    st.subheader("Enter Daily Production Details")

    with st.form("production_form"):

        col1, col2 = st.columns(2)

        with col1:
            production_date = st.date_input("Production Date")

            machine = st.selectbox(
                "Select Machine",
                ["CNC-1", "CNC-2", "CNC-3"]
            )

        with col2:
            total_produced = st.number_input(
                "Total Pieces Produced",
                min_value=0,
                step=1
            )

            rejected = st.number_input(
                "Rejected Pieces",
                min_value=0,
                step=1
            )

        submit = st.form_submit_button("Save Production")

        if submit:

            if total_produced == 0:
                st.error("Total production must be greater than zero.")

            elif rejected > total_produced:
                st.error("Rejected pieces cannot exceed total production.")

            else:
                insert_production(
                    str(production_date),
                    machine,
                    int(total_produced),
                    int(rejected)
                )

                st.success("Production details saved!")
                st.rerun()

    st.divider()

    st.subheader("Production Summary")

    if not df.empty:

        total_production = df["total_produced"].sum()
        total_rejection = df["rejected"].sum()
        accepted = total_production - total_rejection

     col1, col2, col3 = st.columns(3)
