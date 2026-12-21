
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

# Page configuration
st.set_page_config(
    page_title="Production Tracking Dashboard",
    page_icon="🏭",
    layout="wide"
)

# Create database table
create_table()

# Dashboard title
st.title("🏭 Production Tracking Dashboard")
st.markdown("Monitor daily production and rejection performance.")

st.divider()

# Production Entry Form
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

            st.success("Production details saved successfully!")
            st.rerun()

st.divider()

# Retrieve production data
df = get_production()

# Dashboard Summary
st.subheader("Production Summary")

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

    # Daily Production Trend
    st.subheader("Daily Production Trend")

    daily_data = df.groupby("date", as_index=False).agg(
        Production=("total_produced", "sum"),
        Rejections=("rejected", "sum")
    )

    fig1 = px.line(
        daily_data,
        x="date",
        y="Production",
        markers=True,
        title="Daily Production Output"
    )

    st.plotly_chart(fig1, use_container_width=True)

    # Machine-wise Production
    st.subheader("Machine-wise Production")

    machine_data = df.groupby("machine", as_index=False).agg(
        Production=("total_produced", "sum"),
        Rejections=("rejected", "sum")
    )

    fig2 = px.bar(
        machine_data,
        x="machine",
        y=["Production", "Rejections"],
        barmode="group",
        title="Production vs Rejections by Machine"
    )

    st.plotly_chart(fig2, use_container_width=True)

    # Production Records
    st.subheader("Production Records")

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No production records available. Enter your first production record above.")

st.divider()
# Quality Analyser
st.subheader("Quality Analyser")

with st.form("quality_form"):

    col1, col2 = st.columns(2)

    with col1:
        quality_date = st.date_input("Rejection Date", key="quality_date")

        quality_machine = st.selectbox(
            "Select Machine",
            ["CNC-1", "CNC-2", "CNC-3"],
            key="quality_machine"
        )

    with col2:
        rejection_reason = st.selectbox(
            "Rejection Reason",
            ["Wrong Size", "Surface Defect", "Weld Crack"]
        )

        rejected_count = st.number_input(
            "Rejected Pieces",
            min_value=1,
            step=1
        )

    save_quality = st.form_submit_button("Save Quality Details")

    if save_quality:
        insert_quality_rejection(
            str(quality_date),
            quality_machine,
            rejection_reason,
            int(rejected_count)
        )

        st.success("Quality details saved successfully!")
        st.rerun()
        # Retrieve quality rejection data
quality_df = get_quality_rejections()

if not quality_df.empty:

    st.divider()
    st.subheader("Rejection Analysis")

    reason_data = quality_df.groupby(
        "reason", as_index=False
    )["rejected_count"].sum()

    fig3 = px.bar(
        reason_data,
        x="reason",
        y="rejected_count",
        title="Rejections by Reason",
        labels={
            "reason": "Rejection Reason",
            "rejected_count": "Rejected Pieces"
        }
    )

    st.plotly_chart(fig3, use_container_width=True)

    st.subheader("Quality Rejection Records")

    st.dataframe(
        quality_df,
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No quality rejection records available yet.")
    # Machine Maintenance Tracker
st.divider()
st.subheader("Machine Maintenance Tracker")

with st.form("maintenance_form"):

    col1, col2 = st.columns(2)

    with col1:
        maintenance_machine = st.selectbox(
            "Select Machine",
            ["CNC-1", "CNC-2", "CNC-3"],
            key="maintenance_machine"
        )

        last_service = st.date_input(
            "Last Service Date",
            key="last_service"
        )

    with col2:
        next_service = st.date_input(
            "Next Service Date",
            key="next_service"
        )

        breakdown = st.text_input("Breakdown Details (if any)")

    save_maintenance = st.form_submit_button("Save Maintenance Details")

    if save_maintenance:

        if next_service < last_service:
            st.error("Next service date cannot be before last service date.")

        else:
            insert_maintenance(
                maintenance_machine,
                str(last_service),
                str(next_service),
                breakdown
            )

            st.success("Maintenance details saved!")
            st.rerun()
            # Retrieve maintenance records
maintenance_df = get_maintenance()

if not maintenance_df.empty:

    st.divider()
    st.subheader("Maintenance Records")

    st.dataframe(
        maintenance_df,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Service Reminders")

    today = pd.Timestamp.today().date()

    for _, row in maintenance_df.iterrows():

        service_date = pd.to_datetime(
            row["next_service_date"]
        ).date()

        if service_date < today:
            st.error(
                f'{row["machine"]}: Service is overdue!'
            )

        elif service_date == today:
            st.warning(
                f'{row["machine"]}: Service is due today!'
            )

        else:
            st.success(
                f'{row["machine"]}: Next service on {service_date}'
            )

else:
    st.info("No maintenance records available yet.")
    # Rejection Prediction using Machine Learning
st.divider()
st.subheader("Rejection Prediction (Decision Tree)")

if not df.empty:

    model, columns = train_model(df)

    if model is not None:

        st.write("Enter production details to predict rejection risk.")

        col1, col2 = st.columns(2)

        with col1:
            prediction_machine = st.selectbox(
                "Select Machine for Prediction",
                ["CNC-1", "CNC-2", "CNC-3"],
                key="prediction_machine"
            )

        with col2:
            prediction_production = st.number_input(
                "Expected Production",
                min_value=1,
                step=1,
                key="prediction_production"
            )

        if st.button("Predict Rejection Risk"):

            result = predict_risk(
                model,
                columns,
                prediction_machine,
                int(prediction_production)
            )

            if result == "High Risk":
                st.error("Prediction: High Risk")
            else:
                st.success("Prediction: Low Risk")

    else:
        st.info(
            "Add production records containing both high and low rejection rates to train the model."
        )

else:
    st.info("Add production records before using rejection prediction.")
st.caption("Production Tracking System | Task 1")

