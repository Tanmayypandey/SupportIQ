
import streamlit as st
import sys
import pandas as pd
from pathlib import Path

# --------------------------------
# 1. Application Path
# --------------------------------

APP_DIR = Path(__file__).resolve().parents[1]
sys.path.append(str(APP_DIR))

# --------------------------------
# 2. Database Imports
# --------------------------------

from database.db import initialize_database, get_all_complaints

# --------------------------------
# 3. Initialize Database
# --------------------------------

initialize_database()

# --------------------------------
# 4. Page Heading
# --------------------------------

st.title("Advanced Analytics")

st.caption(
    "Explore complaint patterns, urgency distribution "
    "and financial complaint insights"
)

st.divider()

# --------------------------------
# 5. Fetch Complaint Records
# --------------------------------

records = get_all_complaints()

if records:

    # Database contains 12 columns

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

    df = pd.DataFrame(records, columns=columns)

    # Convert numeric confidence values safely

    df["Confidence"] = pd.to_numeric(
        df["Confidence"],
        errors="coerce"
    )

    # Convert dates before applying filters

    df["Created At"] = pd.to_datetime(
        df["Created At"],
        errors="coerce"
    )

    # --------------------------------
    # 6. Analytics Filters
    # --------------------------------

    st.subheader("Filter Analytics")

    filter_col1, filter_col2, filter_col3 = st.columns(3)

    with filter_col1:

        category_options = sorted(
            df["Predicted Category"].dropna().unique()
        )

        selected_category = st.multiselect(
            "Complaint Category",
            options=category_options,
            default=category_options
        )

    with filter_col2:

        urgency_options = sorted(
            df["Urgency"].dropna().unique()
        )

        selected_urgency = st.multiselect(
            "Urgency Level",
            options=urgency_options,
            default=urgency_options
        )

    with filter_col3:

        status_options = sorted(
            df["Status"].dropna().unique()
        )

        selected_status = st.multiselect(
            "Complaint Status",
            options=status_options,
            default=status_options
        )

    # --------------------------------
    # 7. Date Range Filter
    # --------------------------------

    st.divider()

    st.subheader("Date Range Filter")

    valid_dates = df["Created At"].dropna()

    start_date = None
    end_date = None

    if not valid_dates.empty:

        min_date = valid_dates.min().date()
        max_date = valid_dates.max().date()

        date_col1, date_col2 = st.columns(2)

        with date_col1:

            start_date = st.date_input(
                "Start Date",
                value=min_date,
                min_value=min_date,
                max_value=max_date
            )

        with date_col2:

            end_date = st.date_input(
                "End Date",
                value=max_date,
                min_value=min_date,
                max_value=max_date
            )

    # --------------------------------
    # 8. Apply All Filters
    # --------------------------------

    filtered_df = df[
        df["Predicted Category"].isin(selected_category)
        & df["Urgency"].isin(selected_urgency)
        & df["Status"].isin(selected_status)
    ].copy()

    if (
        start_date is not None
        and end_date is not None
        and start_date <= end_date
    ):

        filtered_df = filtered_df[
            filtered_df["Created At"].dt.date.between(
                start_date,
                end_date
            )
        ]

    elif (
        start_date is not None
        and end_date is not None
        and start_date > end_date
    ):

        st.warning(
            "Start date cannot be after end date."
        )

        filtered_df = filtered_df.iloc[0:0]

    st.caption(
        f"Showing {len(filtered_df)} of {len(df)} complaints"
    )

    # --------------------------------
    # 9. Analytics Overview
    # --------------------------------

    st.divider()

    st.subheader("Analytics Overview")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Total Complaints",
            len(filtered_df)
        )

    with col2:

        average_confidence = (
            filtered_df["Confidence"].mean()
            if not filtered_df.empty else 0
        )

        st.metric(
            "Average Confidence",
            f"{average_confidence:.2f}%"
        )

    with col3:

        high_urgency = len(
            filtered_df[
                filtered_df["Urgency"] == "High"
            ]
        )

        st.metric(
            "High Urgency Cases",
            high_urgency
        )

    # --------------------------------
    # 10. Analytics Sections
    # --------------------------------

    if filtered_df.empty:

        st.warning(
            "No complaints match the selected filters. "
            "Please change your filter selections."
        )

    else:

        st.success(
            "Complaint analytics data loaded successfully!"
        )

        # --------------------------------
        # 10.1 Complaint Category Distribution
        # --------------------------------

        st.divider()

        st.subheader("Complaint Category Distribution")

        category_counts = (
            filtered_df["Predicted Category"]
            .value_counts()
            .reset_index()
        )

        category_counts.columns = [
            "Category",
            "Number of Complaints"
        ]

        st.bar_chart(
            category_counts,
            x="Category",
            y="Number of Complaints",
            use_container_width=True
        )

        st.dataframe(
            category_counts,
            use_container_width=True,
            hide_index=True
        )

        # --------------------------------
        # 10.2 Urgency Distribution
        # --------------------------------

        st.divider()

        st.subheader("Urgency Distribution")

        urgency_counts = (
            filtered_df["Urgency"]
            .value_counts()
            .reset_index()
        )

        urgency_counts.columns = [
            "Urgency Level",
            "Number of Complaints"
        ]

        st.bar_chart(
            urgency_counts,
            x="Urgency Level",
            y="Number of Complaints",
            use_container_width=True
        )

        # --------------------------------
        # 10.3 Complaint Status Distribution
        # --------------------------------

        st.divider()

        st.subheader("Complaint Status Distribution")

        status_counts = (
            filtered_df["Status"]
            .value_counts()
            .reset_index()
        )

        status_counts.columns = [
            "Status",
            "Number of Complaints"
        ]

        st.bar_chart(
            status_counts,
            x="Status",
            y="Number of Complaints",
            use_container_width=True
        )

        # --------------------------------
        # 10.4 Escalation Analysis
        # --------------------------------

        st.divider()

        st.subheader("Escalation Analysis")

        escalation_counts = (
            filtered_df["Escalation Decision"]
            .value_counts()
            .reset_index()
        )

        escalation_counts.columns = [
            "Escalation Decision",
            "Number of Complaints"
        ]

        st.bar_chart(
            escalation_counts,
            x="Escalation Decision",
            y="Number of Complaints",
            use_container_width=True
        )

        # --------------------------------
        # 10.5 Complaint Trend Analysis
        # --------------------------------

        st.divider()

        st.subheader("Complaint Trend Analysis")

        trend_df = filtered_df.dropna(
            subset=["Created At"]
        ).copy()

        if not trend_df.empty:

            trend_df["Complaint Date"] = (
                trend_df["Created At"].dt.date
            )

            daily_counts = (
                trend_df.groupby("Complaint Date")
                .size()
                .reset_index(
                    name="Number of Complaints"
                )
            )

            st.line_chart(
                daily_counts,
                x="Complaint Date",
                y="Number of Complaints",
                use_container_width=True
            )

        else:

            st.info(
                "No valid complaint dates available."
            )

        # --------------------------------
        # 10.6 Confidence Score Analysis
        # --------------------------------

        st.divider()

        st.subheader("Confidence Score Analysis")

        confidence_df = filtered_df.dropna(
            subset=["Confidence"]
        ).copy()

        confidence_df["Confidence Level"] = pd.cut(
            confidence_df["Confidence"],
            bins=[-1, 60, 80, 100],
            labels=["Low", "Medium", "High"],
            include_lowest=True
        )

        confidence_counts = (
            confidence_df["Confidence Level"]
            .value_counts()
            .reindex(
                ["Low", "Medium", "High"],
                fill_value=0
            )
            .reset_index()
        )

        confidence_counts.columns = [
            "Confidence Level",
            "Number of Complaints"
        ]

        st.bar_chart(
            confidence_counts,
            x="Confidence Level",
            y="Number of Complaints",
            use_container_width=True
        )

        st.dataframe(
            confidence_counts,
            use_container_width=True,
            hide_index=True
        )

        # --------------------------------
        # 10.7 Recent Complaint Records
        # --------------------------------

        st.divider()

        st.subheader("Recent Complaint Records")

        recent_df = filtered_df.head(10)

        st.dataframe(
            recent_df[
                [
                    "ID",
                    "Predicted Category",
                    "Confidence",
                    "Urgency",
                    "Escalation Decision",
                    "Status",
                    "Created At"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

        # --------------------------------
        # 10.8 Analytics Summary
        # --------------------------------

        st.divider()

        st.subheader("Analytics Summary")

        total_filtered = len(filtered_df)

        most_common_category = (
            filtered_df["Predicted Category"]
            .mode()
            .iloc[0]
        )

        high_urgency_count = len(
            filtered_df[
                filtered_df["Urgency"] == "High"
            ]
        )

        escalation_count = len(
            filtered_df[
                filtered_df["Escalation Decision"]
                .astype(str)
                .str.contains(
                    "escalat",
                    case=False,
                    na=False
                )
            ]
        )

        summary_col1, summary_col2 = st.columns(2)

        with summary_col1:

            st.write(
                "**Most Common Complaint Category**"
            )

            st.info(most_common_category)

            st.write(
                "**Total Filtered Complaints**"
            )

            st.info(total_filtered)

        with summary_col2:

            st.write(
                "**High Urgency Complaints**"
            )

            st.warning(high_urgency_count)

            st.write(
                "**Escalation-related Complaints**"
            )

            st.info(escalation_count)

        # --------------------------------
        # 10.9 Export Analytics Report
        # --------------------------------

        st.divider()

        st.subheader("Export Analytics Report")

        export_df = filtered_df.copy()

        csv_data = export_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="Download Analytics Report",
            data=csv_data,
            file_name="SupportIQ_Analytics_Report.csv",
            mime="text/csv",
            use_container_width=True
        )

else:

    # --------------------------------
    # No Data Available
    # --------------------------------

    st.info(
        "No complaint data available. "
        "Analyze complaints to generate analytics."
    )

# --------------------------------
# 11. Footer
# --------------------------------

st.divider()

st.caption(
    "SupportIQ | Advanced Analytics"
)
