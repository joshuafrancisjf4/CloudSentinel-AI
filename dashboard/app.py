
import json
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = PROJECT_ROOT / "src"
REPORT_DIR = SRC_DIR / "reports"

sys.path.insert(0, str(SRC_DIR))

from lambda_function import lambda_handler


# Page configuration
st.set_page_config(
    page_title="CloudSentinel AI",
    page_icon="☁️",
    layout="wide"
)

# Custom styling
st.markdown("""
<style>
    .main {
        background-color: #0E1117;
    }
    div[data-testid="stMetric"] {
        background-color: #1B2333;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #303B50;
    }
</style>
""", unsafe_allow_html=True)


# Load report
def load_report(report_path):
    with open(report_path, "r", encoding="utf-8") as file:
        return json.load(file)


# Sidebar
st.sidebar.title("☁️ CloudSentinel AI")
st.sidebar.caption("AWS Cloud FinOps Monitor")

st.sidebar.markdown("---")

report_mode = st.sidebar.radio(
    "Report source",
    ["Demo report", "Latest AWS scan"]
)

st.sidebar.markdown("---")
st.sidebar.caption("Version 2 | AWS Resource Monitoring")


# Dashboard heading
st.title("☁️ CloudSentinel AI")
st.subheader("Cloud Resource Discovery & Cost Intelligence")

st.caption(
    "Monitor potentially unused AWS resources and estimated costs."
)

# Live scan button
if st.button("🔄 Run Live AWS Scan", type="primary"):

    with st.spinner("Scanning enabled AWS regions..."):
        try:
            report = lambda_handler()
            st.session_state["latest_scan"] = report
            st.success("AWS scan completed!")
        except Exception as error:
            st.error(f"Scan failed: {error}")


# Select report
if report_mode == "Demo report":
    report_path = REPORT_DIR / "cloudsentinel_demo_report.json"

    if not report_path.exists():
        st.warning("Demo report not found. Generate it first.")
        st.stop()

    report = load_report(report_path)

else:
    if "latest_scan" in st.session_state:
        report = st.session_state["latest_scan"]
    else:
        scan_files = sorted(REPORT_DIR.glob("scan_*.json"))

        if not scan_files:
            st.warning("No AWS scan reports found. Run a live scan.")
            st.stop()

        report = load_report(scan_files[-1])


# Report information
st.markdown("---")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Findings",
    report.get("total_findings", 0)
)

col2.metric(
    "Regions Scanned",
    len(report.get("regions_scanned", []))
)

cost_summary = report.get("cost_summary", {})

col3.metric(
    "Estimated Monthly Cost",
    f"${cost_summary.get('known_estimated_monthly_cost_usd', 0):,.2f}"
)

st.caption(
    f"Report type: {report.get('report_type', 'AWS scan')} | "
    f"Status: {report.get('scan_status', 'Unknown')}"
)

# Findings
st.markdown("---")
st.header("Resource Findings")

findings = report.get("findings", [])

if findings:
    df = pd.DataFrame(findings)

    display_columns = [
        column for column in [
            "service",
            "resource_id",
            "finding_type",
            "name",
            "region",
            "severity",
            "estimated_monthly_cost_usd",
            "cost_estimate_status"
        ]
        if column in df.columns
    ]

    st.dataframe(
        df[display_columns],
        use_container_width=True,
        hide_index=True
    )

    # Finding chart
    st.subheader("Findings by Resource Type")

    chart_data = (
        df["finding_type"]
        .value_counts()
        .reset_index()
    )

    chart_data.columns = ["Resource Type", "Count"]

    fig = px.bar(
        chart_data,
        x="Resource Type",
        y="Count",
        title="Detected Resource Categories",
        color="Count"
    )

    st.plotly_chart(fig, use_container_width=True)

    # Recommendations
    st.subheader("Optimization Recommendations")

    for finding in findings:
        with st.expander(
            f"{finding.get('name', 'Unnamed')} "
            f"({finding.get('resource_id', 'Unknown')})"
        ):
            st.write("**Finding:**", finding.get("finding_type"))
            st.write("**Severity:**", finding.get("severity"))
            st.write(
                "**Recommendation:**",
                finding.get("recommendation")
            )

else:
    st.info(
        "No potentially unused resources were detected "
        "in this report."
    )

# Footer
st.markdown("---")
st.caption(
    "CloudSentinel AI | AWS resource discovery prototype | "
    "Cost figures are estimates, not actual AWS billing data."
)
