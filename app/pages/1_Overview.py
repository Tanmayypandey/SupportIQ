
import streamlit as st
import sys
import pandas as pd
from pathlib import Path

# =====================================================
# 1. APPLICATION PATH
# =====================================================

APP_DIR = Path(__file__).resolve().parents[1]
sys.path.append(str(APP_DIR))

# =====================================================
# 2. DATABASE IMPORT
# =====================================================

from database.db import initialize_database, get_all_complaints

initialize_database()

# =====================================================
# 3. PAGE CONFIGURATION
# =====================================================

st.title("SupportIQ Overview Dashboard")

st.caption(
    "Financial Complaint Intelligence | "
    "AI-powered Complaint Analytics Platform"
)

st.divider()

# =====================================================
# 4. FETCH DATABASE RECORDS
# =====================================================

columns = [
    "ID",
    "Complaint",
    "Predicted Category",
    "Confidence",
    "Urgency",
    "Escalation Decision",
    "Status",
    "Created At",
    "Confidence Level",
    "Confidence Explanation",
    "Review Priority",
    "Review Reason"
]

records = get_all_complaints()

df = pd.DataFrame(records, columns=columns)

# =====================================================
# 5. DATA PREPARATION
# =====================================================

if not df.empty:

    # Convert confidence into numeric format
    df["Confidence"] = pd.to_numeric(
        df["Confidence"],
        errors="coerce"
    )

    # Convert database timestamps
    df["Created At"] = pd.to_datetime(
        df["Created At"],
        errors="coerce"
    )

    # Handle missing values
    text_columns = [
        "Complaint",
        "Predicted Category",
        "Urgency",
        "Escalation Decision",
        "Status",
        "Confidence Level",
        "Confidence Explanation",
        "Review Priority",
        "Review Reason"
    ]

    for column in text_columns:

        df[column] = (
            df[column]
            .fillna("Not Available")
            .astype(str)
        )

# =====================================================
# 6. DASHBOARD FILTERS
# =====================================================

st.subheader("Dashboard Filters")

if not df.empty:

    filter_col1, filter_col2 = st.columns(2)

    with filter_col1:

        categories = sorted(
            df["Predicted Category"].unique().tolist()
        )

        selected_categories = st.multiselect(
            "Complaint Category",
            options=categories,
            default=categories,
            key="dashboard_category_filter"
        )

        urgency_options = sorted(
            df["Urgency"].unique().tolist()
        )

        selected_urgency = st.multiselect(
            "Urgency Level",
            options=urgency_options,
            default=urgency_options,
            key="dashboard_urgency_filter"
        )

    with filter_col2:

        status_options = sorted(
            df["Status"].unique().tolist()
        )

        selected_status = st.multiselect(
            "Complaint Status",
            options=status_options,
            default=status_options,
            key="dashboard_status_filter"
        )

        priority_options = sorted(
            df["Review Priority"].unique().tolist()
        )

        selected_priority = st.multiselect(
            "Review Priority",
            options=priority_options,
            default=priority_options,
            key="dashboard_priority_filter"
        )

    # Apply all filters
    filtered_df = df[
        df["Predicted Category"].isin(selected_categories)
        & df["Urgency"].isin(selected_urgency)
        & df["Status"].isin(selected_status)
        & df["Review Priority"].isin(selected_priority)
    ].copy()

    st.caption(
        f"Displaying {len(filtered_df)} out of {len(df)} complaints."
    )

else:

    filtered_df = df

    st.info(
        "No complaint records available. "
        "Analyze complaints using Complaint Analysis "
        "or Batch Processing."
    )

# =====================================================
# 7. DASHBOARD KPI CALCULATIONS
# =====================================================

total = len(filtered_df)

high_urgency = (
    (filtered_df["Urgency"] == "High").sum()
    if total else 0
)

human_review = (
    (filtered_df["Escalation Decision"] == "Human Review").sum()
    if total else 0
)

avg_confidence = (
    filtered_df["Confidence"].mean()
    if total else 0
)

critical_priority = (
    (filtered_df["Review Priority"] == "Critical").sum()
    if total else 0
)

pending = (
    (filtered_df["Status"] == "Pending").sum()
    if total else 0
)

high_confidence = (
    (filtered_df["Confidence Level"] == "High Confidence").sum()
    if total else 0
)

# =====================================================
# 8. MAIN KPI CARDS
# =====================================================

st.divider()

st.subheader("Complaint Performance Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Complaints",
    total
)

col2.metric(
    "High Urgency",
    high_urgency
)

col3.metric(
    "Human Review",
    human_review
)

col4.metric(
    "Average Confidence",
    f"{avg_confidence:.2f}%"
)

# =====================================================
# 9. REVIEW MANAGEMENT KPIs
# =====================================================

st.divider()

st.subheader("Review Management Overview")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Critical Priority",
    critical_priority
)

col2.metric(
    "Pending Complaints",
    pending
)

col3.metric(
    "High Confidence Cases",
    high_confidence
)

# =====================================================
# 10. COMPLAINT CATEGORY ANALYTICS
# =====================================================

st.divider()

st.subheader("Complaint Analytics")

if not filtered_df.empty:

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("#### Complaint Category Distribution")

        category_counts = (
            filtered_df["Predicted Category"]
            .value_counts()
        )

        st.bar_chart(category_counts)

    with col2:

        st.markdown("#### Escalation Distribution")

        escalation_counts = (
            filtered_df["Escalation Decision"]
            .value_counts()
        )

        st.bar_chart(escalation_counts)

# =====================================================
# 11. OPERATIONAL ANALYTICS
# =====================================================

if not filtered_df.empty:

    st.divider()

    st.subheader("Operational Analytics")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("#### Urgency Distribution")

        urgency_counts = (
            filtered_df["Urgency"]
            .value_counts()
        )

        st.bar_chart(urgency_counts)

    with col2:

        st.markdown("#### Complaint Status Distribution")

        status_counts = (
            filtered_df["Status"]
            .value_counts()
        )

        st.bar_chart(status_counts)

# =====================================================
# 12. CONFIDENCE ANALYTICS
# =====================================================

if not filtered_df.empty:

    st.divider()

    st.subheader("Confidence Level Analysis")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("#### Confidence Distribution")

        confidence_counts = (
            filtered_df["Confidence Level"]
            .value_counts()
        )

        st.bar_chart(confidence_counts)

    with col2:

        st.markdown("#### Average Confidence by Category")

        category_confidence = (
            filtered_df
            .groupby("Predicted Category")["Confidence"]
            .mean()
            .dropna()
            .sort_values(ascending=False)
        )

        st.bar_chart(category_confidence)

# =====================================================
# 13. REVIEW PRIORITY ANALYTICS
# =====================================================

if not filtered_df.empty:

    st.divider()

    st.subheader("Human Review Priority Analysis")

    priority_counts = (
        filtered_df["Review Priority"]
        .value_counts()
    )

    st.bar_chart(priority_counts)

# =====================================================
# 14. COMPLAINT TREND ANALYSIS
# STEP 15.7.3
# =====================================================

st.divider()

st.subheader("Complaint Trend Analysis")

if not filtered_df.empty:

    trend_col1, trend_col2 = st.columns([2, 1])

    with trend_col1:

        trend_type = st.selectbox(
            "Select Trend Period",
            options=[
                "Daily",
                "Weekly",
                "Monthly"
            ],
            key="dashboard_trend_period"
        )

    trend_df = filtered_df.dropna(
        subset=["Created At"]
    ).copy()

    if not trend_df.empty:

        if trend_type == "Daily":

            trend_df["Trend Period"] = (
                trend_df["Created At"].dt.date
            )

        elif trend_type == "Weekly":

            trend_df["Trend Period"] = (
                trend_df["Created At"]
                .dt.to_period("W")
                .dt.start_time
            )

        else:

            trend_df["Trend Period"] = (
                trend_df["Created At"]
                .dt.to_period("M")
                .dt.start_time
            )

        trend_counts = (
            trend_df
            .groupby("Trend Period")
            .size()
            .reset_index(name="Complaint Count")
            .sort_values("Trend Period")
        )

        st.markdown(
            f"#### {trend_type} Complaint Volume"
        )

        st.line_chart(
            trend_counts.set_index("Trend Period")[
                "Complaint Count"
            ]
        )

        st.dataframe(
            trend_counts,
            use_container_width=True,
            hide_index=True
        )

        st.metric(
            "Total Complaints in Trend",
            int(trend_counts["Complaint Count"].sum())
        )

    else:

        st.info(
            "Valid complaint dates are not available "
            "for trend analysis."
        )

else:

    st.info(
        "No filtered complaint data available for trend analysis."
    )

# =====================================================
# 15. ADVANCED PERFORMANCE INSIGHTS
# STEP 15.7.4
# =====================================================

st.divider()

st.subheader("Advanced Performance Insights")

if not filtered_df.empty:

    # -----------------------------------------------
    # 15.1 Category-wise Performance
    # -----------------------------------------------

    st.markdown("#### Category-wise Performance")

    category_performance = (
        filtered_df
        .groupby("Predicted Category")
        .agg(
            Total_Complaints=("ID", "count"),
            Average_Confidence=("Confidence", "mean"),
            High_Urgency_Cases=(
                "Urgency",
                lambda x: (x == "High").sum()
            ),
            Human_Review_Cases=(
                "Escalation Decision",
                lambda x: (x == "Human Review").sum()
            )
        )
        .reset_index()
    )

    category_performance["Average_Confidence"] = (
        category_performance["Average_Confidence"].round(2)
    )

    category_performance = category_performance.rename(
        columns={
            "Total_Complaints": "Total Complaints",
            "Average_Confidence": "Average Confidence (%)",
            "High_Urgency_Cases": "High Urgency Cases",
            "Human_Review_Cases": "Human Review Cases"
        }
    )

    st.dataframe(
        category_performance,
        use_container_width=True,
        hide_index=True
    )

    # -----------------------------------------------
    # 15.2 Urgency-wise Confidence
    # -----------------------------------------------

    st.markdown("#### Average Confidence by Urgency")

    urgency_confidence = (
        filtered_df
        .groupby("Urgency")["Confidence"]
        .mean()
        .dropna()
        .round(2)
        .sort_values(ascending=False)
    )

    if not urgency_confidence.empty:

        st.bar_chart(urgency_confidence)

    # -----------------------------------------------
    # 15.3 Review Priority Insights
    # -----------------------------------------------

    st.markdown("#### Review Priority Insights")

    priority_insights = (
        filtered_df["Review Priority"]
        .value_counts()
        .rename_axis("Review Priority")
        .reset_index(name="Complaint Count")
    )

    st.dataframe(
        priority_insights,
        use_container_width=True,
        hide_index=True
    )

    # -----------------------------------------------
    # 15.4 Escalation Insights
    # -----------------------------------------------

    st.markdown("#### Escalation Insights")

    escalation_insights = (
        filtered_df["Escalation Decision"]
        .value_counts()
        .rename_axis("Escalation Decision")
        .reset_index(name="Complaint Count")
    )

    st.dataframe(
        escalation_insights,
        use_container_width=True,
        hide_index=True
    )

    # -----------------------------------------------
    # 15.5 Confidence Summary
    # -----------------------------------------------

    st.markdown("#### Confidence Summary")

    valid_confidence = (
        filtered_df["Confidence"].dropna()
    )

    if not valid_confidence.empty:

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Highest Confidence",
            f"{valid_confidence.max():.2f}%"
        )

        col2.metric(
            "Lowest Confidence",
            f"{valid_confidence.min():.2f}%"
        )

        col3.metric(
            "Median Confidence",
            f"{valid_confidence.median():.2f}%"
        )

else:

    st.info(
        "No filtered data available for performance insights."
    )

# =====================================================
# 16. BUSINESS INSIGHTS
# =====================================================

st.divider()

st.subheader("Business Insights Summary")

if not filtered_df.empty:

    st.write(
        f"""
        - **Total Complaints:** {total}

        - **High Urgency Cases:** {high_urgency}

        - **Human Review Cases:** {human_review}

        - **Critical Review Cases:** {critical_priority}

        - **Pending Complaints:** {pending}

        - **High Confidence Cases:** {high_confidence}

        - **Average Prediction Confidence:** {avg_confidence:.2f}%
        """
    )

else:

    st.info(
        "Business insights will appear when matching "
        "complaint records are available."
    )

# =====================================================
# 17. RECENT COMPLAINTS
# =====================================================

st.divider()

st.subheader("Recent Complaints")

if not filtered_df.empty:

    recent_columns = [
        "ID",
        "Predicted Category",
        "Confidence",
        "Confidence Level",
        "Urgency",
        "Review Priority",
        "Escalation Decision",
        "Status",
        "Created At"
    ]

    recent_df = filtered_df.head(5)

    st.dataframe(
        recent_df[recent_columns],
        use_container_width=True,
        hide_index=True
    )

else:

    st.info(
        "No recent complaints match the selected filters."
    )

# =====================================================
# 18. DASHBOARD EXPORT
# STEP 15.7.5
# =====================================================

st.divider()

st.subheader("Dashboard Export & Reporting")

if not filtered_df.empty:

    # -----------------------------------------------
    # 18.1 CSV Export
    # -----------------------------------------------

    st.markdown("#### Download Complaint Data")

    export_df = filtered_df.copy()

    csv_data = export_df.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="Download Filtered Complaints CSV",
        data=csv_data,
        file_name="supportiq_filtered_complaints.csv",
        mime="text/csv",
        use_container_width=True
    )

    # -----------------------------------------------
    # 18.2 Reporting Summary
    # -----------------------------------------------

    st.markdown("#### Download Dashboard Summary")

    report_text = f"""
SUPPORTIQ
FINANCIAL COMPLAINT INTELLIGENCE
DASHBOARD REPORT

========================================

REPORT SUMMARY

Total Complaints: {total}

High Urgency Cases: {high_urgency}

Human Review Cases: {human_review}

Critical Priority Cases: {critical_priority}

Pending Complaints: {pending}

High Confidence Cases: {high_confidence}

Average Confidence: {avg_confidence:.2f}%

========================================

FILTER INFORMATION

Selected Categories:
{", ".join(selected_categories)}

Selected Urgency:
{", ".join(selected_urgency)}

Selected Status:
{", ".join(selected_status)}

Selected Review Priority:
{", ".join(selected_priority)}

========================================

CATEGORY DISTRIBUTION

{filtered_df["Predicted Category"].value_counts().to_string()}

========================================

URGENCY DISTRIBUTION

{filtered_df["Urgency"].value_counts().to_string()}

========================================

STATUS DISTRIBUTION

{filtered_df["Status"].value_counts().to_string()}

========================================

REVIEW PRIORITY DISTRIBUTION

{filtered_df["Review Priority"].value_counts().to_string()}

========================================

ESCALATION DISTRIBUTION

{filtered_df["Escalation Decision"].value_counts().to_string()}

========================================

Note:
Confidence represents the model's predicted class probability.
Urgency, escalation and review priority are rule-based
application outputs, not independently trained ML predictions.

Generated by SupportIQ Dashboard.
"""

    st.download_button(
        label="Download Dashboard Summary Report",
        data=report_text.encode("utf-8"),
        file_name="supportiq_dashboard_report.txt",
        mime="text/plain",
        use_container_width=True
    )

else:

    st.info(
        "Export options will become available when "
        "complaints match the selected filters."
    )

# =====================================================
# 19. FOOTER
# =====================================================

st.divider()

st.caption(
    "SupportIQ | AI-powered Financial Complaint "
    "Intelligence Platform"
)
