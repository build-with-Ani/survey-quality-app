import streamlit as st
import pandas as pd
from modules import cleaning, weights, reporting
import os

st.set_page_config(page_title="SmartSurveyClean", layout="wide")

st.title("SmartSurveyClean: Survey Quality Checker")

st.markdown(
    """
    **Welcome!**  
    This tool helps you clean survey data, detect outliers, apply weights, and generate reports.
    You can upload your survey CSV or Excel file and follow each step below.
    """
)

# --- Upload survey file ---
uploaded_file = st.file_uploader(
    "Upload your survey CSV or Excel file",
    type=["csv", "xlsx", "xls"],
    key="survey_file_uploader"
)

if uploaded_file:
    if uploaded_file.name.endswith(('.xls', '.xlsx')):
        df = pd.read_excel(uploaded_file)
    else:
        df = pd.read_csv(uploaded_file)

    st.subheader("Preview of Data")
    st.info("This is a preview of your survey data. Scroll to see all columns.")
    st.dataframe(df.head())

    # --- Stage 1: Cleaning ---
    st.subheader("Missing Values & Imputation")
    st.info("Select a method to fill missing numeric values automatically.")
    missing_method = st.selectbox("Select imputation method", ["Mean", "Median", "KNN"])
    imputed_df = cleaning.handle_missing(df, method=missing_method)
    st.write(imputed_df.head())

    # --- Stage 1b: Outlier detection ---
    numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
    if numeric_cols:
        st.subheader("Outlier Detection")
        st.info("Select a numeric column and a method to detect and handle outliers.")
        column_to_check = st.selectbox("Select numeric column for outlier detection", numeric_cols)
        outlier_method = st.selectbox("Select outlier detection method", ["IQR", "Z-score", "Winsorization"])
        st.write(cleaning.detect_outliers(imputed_df, column_to_check, method=outlier_method))
    else:
        st.info("No numeric columns available for outlier detection.")

    # --- Stage 1c: Rule-based validation ---
    st.subheader("Rule-based Validation")
    st.info("This step checks for invalid values, inconsistencies, or rule violations in your dataset.")
    rule_issues = cleaning.validate_rules(imputed_df)
    st.write(rule_issues)

    # --- Stage 2: Apply weights ---
    st.subheader("Weighted Summary")
    st.info("Weighted mean and counts are computed. Margins of error are also displayed for numeric columns.")
    if numeric_cols:
        weighted_summary, margin_error = weights.apply_weights(imputed_df, column_to_check, calculate_moe=True)
        st.write(weighted_summary)
        st.write("Margins of Error:")
        st.write(margin_error)
    else:
        weighted_summary = None
        st.info("Weighted summary only available for numeric columns.")

    # --- Stage 3: Generate report ---
    st.subheader("Generate Report")
    st.info("Auto-generated report includes weighted summary, raw data preview, and visualizations.")
    report_html = reporting.generate_report(imputed_df, weighted_summary)
    st.markdown(report_html, unsafe_allow_html=True)

    # --- Dashboard preview ---
    st.subheader("Dashboard Preview")
    st.info("Simple interactive dashboard with numeric summaries and bar charts.")
    reporting.generate_dashboard(imputed_df)

    # --- Workflow logs ---
    st.subheader("Workflow Logs")
    st.info("Displays a log of all actions performed in the workflow for transparency.")
    workflow_logs = reporting.get_workflow_logs()
    st.text_area("Logs", "\n".join(workflow_logs), height=200)
