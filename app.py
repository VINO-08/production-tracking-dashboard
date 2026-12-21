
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


# PAGE CONFIGURATION
st.set_page_config(
    page_title="Production Management System",
    page_icon="🏭",
    layout="wide"
)


# CREATE DATABASE TABLES
create_table()


# RETRIEVE DATA
df = get_production()
quality_df = get_quality_rejections()
maintenance_df = get_maintenance()


# TOP NAVIGATION BAR
if "page" not in st.session_state:
    st.session_state.page = "Home"


# CUSTOM CSS
st.markdown("""
<style>

/* Main Page Background */
.stApp {
    background-color: #123B2A;
    color: #FFFFFF;
}

/* Main headings and normal page text */
.stApp h1, .stApp h2, .stApp h3, .stApp h4 {
    color: #FFFFFF !important;
}

.stApp p,
.stApp label {
    color: #FFFFFF;
}

/* Top navigation buttons */
div.stButton > button {
    width: 100%;
    min-height: 45px;
    border-radius: 8px;
    font-weight: bold;
    border: 1px solid #86C7A5;
    white-space: nowrap;
}

div.stButton > button[kind="primary"] {
    background-color: #A7F3D0 !important;
    color: #123B2A !important;
    border: 2px solid #A7F3D0 !important;
}

div.stButton > button[kind="secondary"] {
    background-color: #FFFFFF !important;
    color: #123B2A !important;
    border: 1px solid #86C7A5 !important;
}

div.stButton > button p,
div.stButton > button span {
    color: inherit !important;
}

/* Metric cards */
div[data-testid="stMetric"] {
    background-color: #FFFFFF !important;
    padding: 15px;
    border-radius: 10px;
    border: 1px solid #86C7A5;
}

div[data-testid="stMetric"] * {
    color: #123B2A !important;
    -webkit-text-fill-color: #123B2A !important;
    opacity: 1 !important;
    visibility: visible !important;
}

/* White form containers */
div[data-testid="stForm"] {
    background-color: #FFFFFF !important;
    padding: 20px;
    border-radius: 10px;
    border: 1px solid #86C7A5;
}

div[data-testid="stForm"] label,
div[data-testid="stForm"] p,
div[data-testid="stForm"] span {
    color: #123B2A !important;
}

div[data-testid="stForm"] input,
div[data-testid="stForm"] textarea {
    color: #123B2A !important;
    background-color: #FFFFFF !important;
}

/* Form submit buttons */
div[data-testid="stForm"] button {
    background-color: #16804A !important;
    color: #FFFFFF !important;
    border: 1px solid #16804A !important;
    border-radius: 8px;
}

div[data-testid="stForm"] button p,
div[data-testid="stForm"] button span {
    color: #FFFFFF !important;
}

/* Service reminders and System Modules */
div[data-testid="stAlert"] {
    background-color: #FFFFFF !important;
    border: 1px solid #86C7A5 !important;
    border-radius: 10px !important;
}

div[data-testid="stAlert"] p,
div[data-testid="stAlert"] span,
div[data-testid="stAlert"] div,
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] * {
    color: #123B2A !important;
}

/* Data tables */
div[data-testid="stDataFrame"] {
    background-color: #FFFFFF;
    border-radius: 10px;
}

/* Divider */
hr {
    border-color: #86C7A5;
}

/* Footer */
.stCaption {
    color: #D7F5E5 !important;
}

</style>
""", unsafe_allow_html=True)


# NAVIGATION OPTIONS
pages = [
    ("🏠 Home", "Home"),
    ("🏭 Production", "Production"),
    ("🔍 Quality", "Quality"),
    ("🔧 Maintenance", "Maintenance"),
    ("🤖 ML Prediction", "ML Prediction")
]

nav_columns = st.columns(5)

for col, (label, page) in zip(nav_columns, pages):

    with col:

        if st.button(
            label,
            key=f"nav_{page}",
            type="primary" if st.session_state.page == page else "secondary"
        ):

            st.session_state.page = page
            st.rerun()


st.divider()


# HOME PAGE
if st.session_state.page == "Home":

    st.title("🏭 Production Management System")

    st.markdown(
        "Welcome to the Production Management Dashboard."
    )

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

        col1.metric(
            "Total Production",
            f"{total_production:,}"
        )

        col2.metric(
            "Total Rejections",
            f"{total_rejection:,}"
        )

        col3.metric(
            "Accepted Pieces",
            f"{accepted:,}"
        )

        col4.metric(
            "Rejection Rate",
            f"{rejection_percentage:.2f}%"
        )

        st.divider()

        st.subheader("Daily Production Overview")

        daily_data = df.groupby(
            "date",
            as_index=False
        ).agg(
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

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:

        st.info(
            "No production records available yet."
        )

    st.divider()

    st.subheader("System Modules")

    col1, col2 = st.columns(2)

    with col1:

        st.info(
            "🏭 Production Tracking\n\nMonitor daily production."
        )

        st.info(
            "🔍 Quality Analysis\n\nAnalyse rejection reasons."
        )

    with col2:

        st.info(
            "🔧 Maintenance Tracker\n\nMonitor machine servicing."
        )

        st.info(
            "🤖 ML Prediction\n\nPredict production rejection risk."
        )


# PRODUCTION PAGE
elif st.session_state.page == "Production":

    st.title("🏭 Production Management")

    st.markdown(
        "Enter and monitor daily production details."
    )

    st.divider()

    st.subheader("Enter Daily Production Details")

    with st.form("production_form"):

        col1, col2 = st.columns(2)

        with col1:

            production_date = st.date_input(
                "Production Date"
            )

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

        submit = st.form_submit_button(
            "Save Production"
        )

        if submit:

            if total_produced == 0:

                st.error(
                    "Total production must be greater than zero."
                )

            elif rejected > total_produced:

                st.error(
                    "Rejected pieces cannot exceed total production."
                )

            else:

                insert_production(
                    str(production_date),
                    machine,
                    int(total_produced),
                    int(rejected)
                )

                st.success(
                    "Production details saved!"
                )

                st.rerun()

    st.divider()

    st.subheader("Production Summary")

    if not df.empty:

        total_production = df["total_produced"].sum()
        total_rejection = df["rejected"].sum()
        accepted = total_production - total_rejection

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Production",
            f"{total_production:,}"
        )

        col2.metric(
            "Total Rejections",
            f"{total_rejection:,}"
        )

        col3.metric(
            "Accepted Pieces",
            f"{accepted:,}"
        )
                st.divider()

        st.subheader("📊 Production Performance Insights")

        machine_performance = df.groupby(
            "machine",
            as_index=False
        ).agg(
            Production=("total_produced", "sum"),
            Rejections=("rejected", "sum")
        )

        machine_performance["Efficiency"] = (
            (machine_performance["Production"] -
             machine_performance["Rejections"])
            / machine_performance["Production"] * 100
        )

        highest_production = machine_performance.loc[
            machine_performance["Production"].idxmax()
        ]

        highest_rejection = machine_performance.loc[
            machine_performance["Rejections"].idxmax()
        ]

        overall_efficiency = (
            accepted / total_production * 100
            if total_production > 0 else 0
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Highest Production",
            highest_production["machine"]
        )

        col2.metric(
            "Most Rejections",
            highest_rejection["machine"]
        )

        col3.metric(
            "Overall Efficiency",
            f"{overall_efficiency:.2f}%"
        )

        st.subheader("Machine-wise Performance")

        st.dataframe(
            machine_performance,
            use_container_width=True,
            hide_index=True
        )

        daily_data = df.groupby(
            "date",
            as_index=False
        ).agg(
            Production=("total_produced", "sum"),
            Rejections=("rejected", "sum")
        )

        fig1 = px.line(
            daily_data,
            x="date",
            y="Production",
            markers=True,
            title="Daily Production Trend"
        )

        st.plotly_chart(
            fig1,
            use_container_width=True
        )

        machine_data = df.groupby(
            "machine",
            as_index=False
        ).agg(
            Production=("total_produced", "sum"),
            Rejections=("rejected", "sum")
        )

        fig2 = px.bar(
            machine_data,
            x="machine",
            y=["Production", "Rejections"],
            barmode="group",
            title="Machine-wise Production"
        )

        st.plotly_chart(
            fig2,
            use_container_width=True
        )

        st.subheader("Production Records")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No production records available yet."
        )


# QUALITY PAGE
elif st.session_state.page == "Quality":

    st.title("🔍 Quality Analyser")

    st.markdown(
        "Monitor and analyse production rejections."
    )

    st.divider()

    st.subheader("Enter Quality Details")

    with st.form("quality_form"):

        col1, col2 = st.columns(2)

        with col1:

            quality_date = st.date_input(
                "Rejection Date",
                key="quality_date"
            )

            quality_machine = st.selectbox(
                "Select Machine",
                ["CNC-1", "CNC-2", "CNC-3"],
                key="quality_machine"
            )

        with col2:

            rejection_reason = st.selectbox(
                "Rejection Reason",
                [
                    "Wrong Size",
                    "Surface Defect",
                    "Weld Crack"
                ]
            )

            rejected_count = st.number_input(
                "Rejected Pieces",
                min_value=1,
                step=1
            )

        save_quality = st.form_submit_button(
            "Save Quality Details"
        )

        if save_quality:

            insert_quality_rejection(
                str(quality_date),
                quality_machine,
                rejection_reason,
                int(rejected_count)
            )

            st.success(
                "Quality details saved!"
            )

            st.rerun()

    st.divider()

    if not quality_df.empty:

        # TOP REJECTION PROBLEMS REPORT
        st.subheader("🏆 Top Rejection Problems Report")

        reason_summary = quality_df.groupby(
            "reason",
            as_index=False
        )["rejected_count"].sum()

        reason_summary = reason_summary.sort_values(
            by="rejected_count",
            ascending=False
        )

        top_reason = reason_summary.iloc[0]

        col1, col2 = st.columns(2)

        col1.metric(
            "Most Common Rejection",
            top_reason["reason"]
        )

        col2.metric(
            "Pieces Rejected",
            int(top_reason["rejected_count"])
        )

        st.subheader("Rejection Ranking")

        st.dataframe(
            reason_summary,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        # REJECTION ANALYSIS
        st.subheader("Rejection Analysis")

        reason_data = quality_df.groupby(
            "reason",
            as_index=False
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

        st.plotly_chart(
            fig3,
            use_container_width=True
        )

        st.subheader("Quality Rejection Records")

        st.dataframe(
            quality_df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No quality rejection records available yet."
        )


# MAINTENANCE PAGE
elif st.session_state.page == "Maintenance":

    st.title("🔧 Machine Maintenance Tracker")

    st.markdown(
        "Monitor machine servicing and maintenance schedules."
    )

    st.divider()

    st.subheader("Enter Maintenance Details")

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

            breakdown = st.text_input(
                "Breakdown Details (if any)"
            )

        save_maintenance = st.form_submit_button(
            "Save Maintenance Details"
        )

        if save_maintenance:

            if next_service < last_service:

                st.error(
                    "Next service date cannot be before last service date."
                )

            else:

                insert_maintenance(
                    maintenance_machine,
                    str(last_service),
                    str(next_service),
                    breakdown
                )

                st.success(
                    "Maintenance details saved!"
                )

                st.rerun()

    st.divider()

    if not maintenance_df.empty:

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

        st.info(
            "No maintenance records available yet."
        )


# MACHINE LEARNING PAGE
elif st.session_state.page == "ML Prediction":

    st.title("🤖 Rejection Prediction")

    st.markdown(
        "Predict production rejection risk using a Decision Tree."
    )

    st.divider()

    if not df.empty:

        model, columns = train_model(df)

        if model is not None:

            st.subheader("Predict Rejection Risk")

            st.write(
                "Enter production details to predict rejection risk."
            )

            col1, col2 = st.columns(2)

            with col1:

                prediction_machine = st.selectbox(
                    "Select Machine",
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

                    st.error(
                        "Prediction: High Risk"
                    )

                else:

                    st.success(
                        "Prediction: Low Risk"
                    )

        else:

            st.info(
                "Add production records containing both high and low rejection rates to train the model."
            )

    else:

        st.info(
            "Add production records before using rejection prediction."
        )


# FOOTER
st.divider()

st.caption(
    "Production Management System | Production | Quality | Maintenance | ML"
)
