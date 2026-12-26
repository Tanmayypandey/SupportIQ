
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

from database.db import (
    initialize_database,
    get_all_complaints,
    update_complaint_status
)

initialize_database()

# --------------------------------
# 3. Page Heading
# --------------------------------

st.title("Human Review Center")

st.caption(
    "Review, investigate and manage financial complaints"
)

st.divider()

# --------------------------------
# 4. Fetch Database Records
# --------------------------------

records = get_all_complaints()

if records:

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

    # --------------------------------
    # 5. Data Preparation
    # --------------------------------

    df["Confidence"] = pd.to_numeric(
        df["Confidence"],
        errors="coerce"
    )

    df["Confidence"] = df["Confidence"].round(2)

    # Handle older records
    df = df.fillna({
        "Confidence Level": "Not Available",
        "Confidence Explanation": "Not Available",
        "Review Priority": "Not Available",
        "Review Reason": "Not Available"
    })

    # --------------------------------
    # 6. Review Overview
    # --------------------------------

    st.subheader("Review Overview")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Cases", len(df))

    with col2:
        st.metric(
            "Pending",
            len(df[df["Status"] == "Pending"])
        )

    with col3:
        st.metric(
            "Under Review",
            len(df[df["Status"] == "Under Review"])
        )

    with col4:
        st.metric(
            "Resolved",
            len(df[df["Status"] == "Resolved"])
        )

    st.divider()

    # --------------------------------
    # 7. Review Priority Overview
    # --------------------------------

    st.subheader("Review Priority Overview")

    priority_order = [
        "Critical",
        "High",
        "Medium",
        "Low"
    ]

    priority_counts = (
        df["Review Priority"]
        .value_counts()
        .reindex(priority_order, fill_value=0)
    )

    priority_columns = st.columns(4)

    for index, priority in enumerate(priority_order):

        with priority_columns[index]:

            st.metric(
                f"{priority} Priority",
                int(priority_counts[priority])
            )

    st.divider()

    # --------------------------------
    # 8. Complaint Queue Filters
    # --------------------------------

    st.subheader("Complaint Queue")

    col1, col2, col3 = st.columns(3)

    with col1:

        selected_status = st.selectbox(
            "Filter by Status",
            [
                "All",
                "Pending",
                "Under Review",
                "Resolved",
                "Rejected"
            ]
        )

    with col2:

        selected_urgency = st.selectbox(
            "Filter by Urgency",
            [
                "All",
                "High",
                "Medium",
                "Low"
            ]
        )

    with col3:

        selected_priority = st.selectbox(
            "Filter by Review Priority",
            [
                "All",
                "Critical",
                "High",
                "Medium",
                "Low",
                "Not Available"
            ]
        )

    filtered_df = df.copy()

    if selected_status != "All":

        filtered_df = filtered_df[
            filtered_df["Status"] == selected_status
        ]

    if selected_urgency != "All":

        filtered_df = filtered_df[
            filtered_df["Urgency"] == selected_urgency
        ]

    if selected_priority != "All":

        filtered_df = filtered_df[
            filtered_df["Review Priority"] == selected_priority
        ]

    # --------------------------------
    # 9. Display Complaint Queue
    # --------------------------------

    display_columns = [
        "ID",
        "Predicted Category",
        "Confidence",
        "Confidence Level",
        "Urgency",
        "Review Priority",
        "Status",
        "Created At"
    ]

    st.dataframe(
        filtered_df[display_columns],
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        f"Showing {len(filtered_df)} of {len(df)} complaints"
    )

    st.divider()

    # --------------------------------
    # 10. Select Complaint
    # --------------------------------

    st.subheader("Review Selected Complaint")

    if not filtered_df.empty:

        complaint_ids = filtered_df["ID"].tolist()

        selected_id = st.selectbox(
            "Select Complaint ID",
            complaint_ids
        )

        selected_complaint = df[
            df["ID"] == selected_id
        ].iloc[0]

        # --------------------------------
        # 11. Complaint Details
        # --------------------------------

        st.markdown("### Complaint Details")

        st.write(selected_complaint["Complaint"])

        col1, col2 = st.columns(2)

        with col1:

            st.write("**Predicted Category:**")

            st.write(
                selected_complaint["Predicted Category"]
            )

            st.write("**Urgency:**")

            st.write(
                selected_complaint["Urgency"]
            )

            st.write("**Escalation Decision:**")

            st.write(
                selected_complaint["Escalation Decision"]
            )

        with col2:

            st.write("**Model Confidence:**")

            confidence = selected_complaint["Confidence"]

            if pd.notna(confidence):
                st.write(f"{confidence:.2f}%")
            else:
                st.write("Not Available")

            st.write("**Confidence Level:**")

            st.write(
                selected_complaint["Confidence Level"]
            )

            st.write("**Review Priority:**")

            priority = selected_complaint["Review Priority"]

            if priority == "Critical":
                st.error(priority)

            elif priority == "High":
                st.warning(priority)

            elif priority == "Medium":
                st.info(priority)

            else:
                st.write(priority)

        st.divider()

        # --------------------------------
        # 12. Confidence Explanation
        # --------------------------------

        st.markdown("### Model Confidence Explanation")

        st.info(
            selected_complaint["Confidence Explanation"]
        )

        st.divider()

        # --------------------------------
        # 13. Review Reason
        # --------------------------------

        st.markdown("### Why Does This Complaint Need Review?")

        st.write(
            selected_complaint["Review Reason"]
        )

        st.divider()

        # --------------------------------
        # 14. Update Case Status
        # --------------------------------

        st.markdown("### Update Case Status")

        status_options = [
            "Pending",
            "Under Review",
            "Resolved",
            "Rejected"
        ]

        current_status = selected_complaint["Status"]

        new_status = st.selectbox(
            "Choose New Status",
            status_options,
            index=status_options.index(current_status),
            key="review_status_update"
        )

        if st.button(
            "Save Status Update",
            type="primary",
            use_container_width=True
        ):

            if new_status == current_status:

                st.info("No status change detected.")

            else:

                updated = update_complaint_status(
                    int(selected_id),
                    new_status
                )

                if updated:

                    st.success(
                        "Complaint status updated successfully!"
                    )

                    st.rerun()

                else:

                    st.error(
                        "Unable to update complaint status."
                    )

    else:

        st.info(
            "No complaints match the selected filters."
        )

else:

    st.info(
        "No complaints available for review. "
        "Analyze a complaint first."
    )

# --------------------------------
# 15. Footer
# --------------------------------

st.divider()

st.caption(
    "SupportIQ | Human Review Management"
)
