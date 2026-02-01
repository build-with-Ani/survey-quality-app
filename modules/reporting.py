from jinja2 import Template
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import base64
import io
import streamlit as st

workflow_logs = []

def log_action(action):
    workflow_logs.append(action)

def get_workflow_logs():
    return workflow_logs

def generate_report(df, weighted_summary):
    log_action("Report generation started")
    html_content = "<h2>Survey Report</h2>"
    if weighted_summary is not None:
        html_content += "<h3>Weighted Summary</h3>"
        html_content += weighted_summary.to_html()
    html_content += "<h3>Raw Data Preview</h3>"
    html_content += df.head().to_html()

    numeric_cols = df.select_dtypes(include=['number']).columns
    if len(numeric_cols) > 0:
        plt.figure(figsize=(4,3))
        sns.histplot(df[numeric_cols[0]], kde=True)
        buf = io.BytesIO()
        plt.savefig(buf, format='png')
        buf.seek(0)
        img_b64 = base64.b64encode(buf.read()).decode('utf-8')
        html_content += f'<h3>Histogram of {numeric_cols[0]}</h3><img src="data:image/png;base64,{img_b64}"/>'
    log_action("Report generation completed")
    return html_content

def generate_dashboard(df):
    numeric_cols = df.select_dtypes(include=['number']).columns
    if len(numeric_cols) > 0:
        chart_data = df[numeric_cols].describe().T
        st.dataframe(chart_data)
        st.bar_chart(df[numeric_cols])
        log_action("Dashboard generated")
