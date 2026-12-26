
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
    get_all_complaints
)

initialize_database()

# --------------------------------
# 3. Page Heading
# --------------------------------

st.title("Complaint History")

st.caption(
    "Explore, search and track previously analyzed financial complaints"
)

st.divider()

# --------------------------------
# 4. Fetch Complaint Records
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

    df = df.fillna({
        "Confidence Level": "Not Available",
        "Confidence Explanation": "Not Available",
        "Review Priority": "Not Available",
        "Review Reason": "Not Available"
    })

    # --------------------------------
    # 6. History Overview
    # --------------------------------

    st.subheader("History Overview")

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "Total Complaints",
            len(df)
        )

    with col2:

        st.metric(
            "High Urgency",
            len(df[df["Urgency"] == "High"])
        )

    with col3:

        st.metric(
            "Pending Cases",
            len(df[df["Status"] == "Pending"])
        )

    with col4:

        st.metric(
            "Critical Priority",
            len(df[df["Review Priority"] == "Critical"])
        )

    st.divider()

    # --------------------------------
    # 7. Advanced Search
    # --------------------------------

    st.subheader("Search Complaint Records")

    search_text = st.text_input(
        "Search by Complaint ID, Text or Category",
        placeholder="Enter ID, keyword or category..."
    )

    filtered_df = df.copy()

    if search_text.strip():

        search_text = search_text.strip()

        mask = (
            filtered_df["ID"]
            .astype(str)
            .str.contains(
                search_text,
                case=False,
                na=False
            )
            |
            filtered_df["Complaint"]
            .str.contains(
                search_text,
                case=False,
                na=False
            )
            |
            filtered_df["Predicted Category"]
            .str.contains(
                search_text,
                case=False,
                na=False
            )
        )

        filtered_df = filtered_df[mask]

    # --------------------------------
    # 8. Advanced Filters
    # --------------------------------

    st.subheader("Filter Complaints")

    col1, col2, col3 = st.columns(3)

    with col1:

        selected_urgency = st.selectbox(
            "Filter by Urgency",
            ["All", "High", "Medium", "Low"]
        )

    with col2:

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

    if selected_urgency != "All":

        filtered_df = filtered_df[
            filtered_df["Urgency"] == selected_urgency
        ]

    if selected_status != "All":

        filtered_df = filtered_df[
            filtered_df["Status"] == selected_status
        ]

    if selected_priority != "All":

        filtered_df = filtered_df[
            filtered_df["Review Priority"] == selected_priority
        ]

    # --------------------------------
    # 9. Complaint Records Table
    # --------------------------------

    st.divider()

    st.subheader("Complaint Records")

    st.caption(
        f"Showing {len(filtered_df)} of {len(df)} complaint records"
    )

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

    # --------------------------------
    # 10. Complaint Details
    # --------------------------------

    st.divider()

    st.subheader("Complaint Details")

    if not filtered_df.empty:

        complaint_ids = filtered_df["ID"].tolist()

        selected_id = st.selectbox(
            "Select Complaint ID to View Details",
            complaint_ids,
            key="history_complaint_selection"
        )

        selected_complaint = filtered_df[
            filtered_df["ID"] == selected_id
        ].iloc[0]

        with st.container(border=True):

            st.markdown(
                f"### Complaint #{int(selected_id)}"
            )

            st.write(
                selected_complaint["Complaint"]
            )

            st.divider()

            col1, col2 = st.columns(2)

            with col1:

                st.write("**Predicted Category**")

                st.write(
                    selected_complaint["Predicted Category"]
                )

                st.write("**Model Confidence**")

                confidence = selected_complaint["Confidence"]

                if pd.notna(confidence):
                    st.write(f"{confidence:.2f}%")
                else:
                    st.write("Not Available")

                st.write("**Confidence Level**")

                st.write(
                    selected_complaint["Confidence Level"]
                )

                st.write("**Urgency**")

                st.write(
                    selected_complaint["Urgency"]
                )

            with col2:

                st.write("**Review Priority**")

                priority = selected_complaint["Review Priority"]

                if priority == "Critical":
                    st.error(priority)

                elif priority == "High":
                    st.warning(priority)

                elif priority == "Medium":
                    st.info(priority)

                else:
                    st.write(priority)

                st.write("**Escalation Decision**")

                st.write(
                    selected_complaint["Escalation Decision"]
                )

                st.write("**Current Status**")

                st.write(
                    selected_complaint["Status"]
                )

                st.write("**Created At**")

                st.write(
                    selected_complaint["Created At"]
                )

            st.divider()

            st.markdown("**Confidence Explanation**")

            st.write(
                selected_complaint["Confidence Explanation"]
            )

            st.markdown("**Review Reason**")

            st.write(
                selected_complaint["Review Reason"]
            )

    else:

        st.info(
            "No complaint records match your search or filters."
        )

    # --------------------------------
    # 11. Download Complaint History
    # --------------------------------

    st.divider()

    st.subheader("Export Complaint History")

    csv_data = filtered_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="Download Complaint History CSV",
        data=csv_data,
        file_name="supportiq_complaint_history.csv",
        mime="text/csv",
        use_container_width=True
    )

else:

    st.info(
        "No complaint records found. "
        "Analyze a complaint first to build your history."
    )

# --------------------------------
# 12. Footer
# --------------------------------

st.divider()

st.caption(
    "SupportIQ | Complaint History Management"
)
