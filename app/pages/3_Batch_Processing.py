
import streamlit as st
import sys
import pandas as pd

from pathlib import Path


# =====================================================
# 1. APPLICATION PATH
# =====================================================

APP_DIR = Path(__file__).resolve().parents[1]
BASE_DIR = APP_DIR.parent

sys.path.append(str(APP_DIR))


# =====================================================
# 2. IMPORT REQUIRED MODULES
# =====================================================

from predict import analyze_complaint

from database.db import (
    initialize_database,
    save_complaint
)


initialize_database()


# =====================================================
# 3. PAGE CONFIGURATION
# =====================================================

st.title("Batch Complaint Processing")

st.caption(
    "Analyze multiple financial complaints using AI"
)

st.divider()


# =====================================================
# 4. HELPER FUNCTIONS
# =====================================================

def create_error_result(
    complaint,
    processing_status,
    error_message
):

    return {

        "Complaint": complaint,

        "Predicted Category": "Not Processed",

        "Confidence": 0,

        "Confidence Level": "Not Available",

        "Confidence Explanation": "Not Available",

        "Urgency": "Not Assessed",

        "Escalation Decision": "Not Processed",

        "Review Priority": "Not Available",

        "Review Reason": "Not Available",

        "Processing Status": processing_status,

        "Database Save Status": "Not Saved",

        "Error Message": error_message

    }


# =====================================================
# 5. UPLOAD COMPLAINT DATASET
# =====================================================

st.subheader("Upload Complaint Dataset")

uploaded_file = st.file_uploader(
    "Upload CSV file",
    type=["csv"],
    help="Your CSV must contain a column named Complaint."
)


if uploaded_file is not None:

    try:

        # ---------------------------------------------
        # Read CSV
        # ---------------------------------------------

        df = pd.read_csv(uploaded_file)

        st.write("Uploaded Dataset Preview")

        st.dataframe(
            df.head(10),
            use_container_width=True,
            hide_index=True
        )

        # ---------------------------------------------
        # Validate CSV Structure
        # ---------------------------------------------

        if "Complaint" not in df.columns:

            st.error(
                "CSV must contain a column named 'Complaint'."
            )

        elif df.empty:

            st.warning(
                "The uploaded CSV contains no records."
            )

        else:

            st.success(
                f"CSV uploaded successfully! "
                f"{len(df)} records found."
            )

            # -----------------------------------------
            # Analyze All Complaints
            # -----------------------------------------

            if st.button(
                "Analyze All Complaints",
                type="primary",
                use_container_width=True
            ):

                complaints = (
                    df["Complaint"]
                    .fillna("")
                    .astype(str)
                    .tolist()
                )

                results = []

                total_complaints = len(complaints)

                processed_count = 0

                empty_count = 0

                prediction_error_count = 0

                database_error_count = 0

                progress = st.progress(0)

                status = st.empty()

                # -------------------------------------
                # Process Complaints Individually
                # -------------------------------------

                for i, complaint in enumerate(complaints):

                    status.write(
                        f"Processing complaint "
                        f"{i + 1} of {total_complaints}"
                    )

                    # ---------------------------------
                    # Handle Empty Complaints
                    # ---------------------------------

                    if not complaint.strip():

                        empty_count += 1

                        results.append(
                            create_error_result(
                                complaint,
                                "Skipped",
                                "Complaint text is empty."
                            )
                        )

                    else:

                        try:

                            # -------------------------
                            # Generate Prediction
                            # -------------------------

                            result = analyze_complaint(
                                complaint
                            )

                            if not isinstance(result, dict):

                                raise ValueError(
                                    "Prediction returned an invalid result."
                                )

                            processed_count += 1

                            result = result.copy()

                            result["Processing Status"] = "Successful"

                            result["Database Save Status"] = "Pending"

                            result["Error Message"] = ""

                            # -------------------------
                            # Save to SQLite
                            # -------------------------

                            try:

                                save_complaint(result)

                                result["Database Save Status"] = "Saved"

                            except Exception as db_error:

                                database_error_count += 1

                                result["Database Save Status"] = "Failed"

                                result["Error Message"] = (
                                    f"Database error: {str(db_error)}"
                                )

                            results.append(result)

                        except Exception as prediction_error:

                            prediction_error_count += 1

                            results.append(
                                create_error_result(
                                    complaint,
                                    "Failed",
                                    str(prediction_error)
                                )
                            )

                    # ---------------------------------
                    # Update Progress
                    # ---------------------------------

                    progress.progress(
                        (i + 1) / total_complaints
                    )

                # -------------------------------------
                # Complete Processing
                # -------------------------------------

                status.success(
                    "Batch processing finished!"
                )

                progress.progress(1.0)

                # -------------------------------------
                # Store Batch Results
                # -------------------------------------

                results_df = pd.DataFrame(results)

                st.session_state["batch_results"] = results_df

                st.session_state["batch_summary"] = {

                    "Total Complaints": total_complaints,

                    "Successfully Analyzed": processed_count,

                    "Empty Complaints": empty_count,

                    "Prediction Errors": prediction_error_count,

                    "Database Errors": database_error_count

                }

                st.success(
                    "Batch processing completed successfully!"
                )

    except pd.errors.EmptyDataError:

        st.error(
            "The uploaded CSV file is empty."
        )

    except pd.errors.ParserError as error:

        st.error(
            f"Invalid CSV format: {error}"
        )

    except UnicodeDecodeError:

        st.error(
            "Unable to read the CSV encoding. "
            "Please upload a UTF-8 encoded CSV file."
        )

    except Exception as error:

        st.error(
            f"Unable to process uploaded CSV: {error}"
        )


# =====================================================
# 6. DISPLAY BATCH RESULTS
# =====================================================

if "batch_results" in st.session_state:

    results_df = st.session_state["batch_results"]

    summary = st.session_state["batch_summary"]

    st.divider()

    st.subheader("Batch Analysis Results")

    # ---------------------------------------------
    # Batch Summary Metrics
    # ---------------------------------------------

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Total Complaints",
            summary["Total Complaints"]
        )

    with col2:

        st.metric(
            "Successfully Analyzed",
            summary["Successfully Analyzed"]
        )

    with col3:

        st.metric(
            "Empty Complaints",
            summary["Empty Complaints"]
        )

    col4, col5 = st.columns(2)

    with col4:

        st.metric(
            "Prediction Errors",
            summary["Prediction Errors"]
        )

    with col5:

        st.metric(
            "Database Errors",
            summary["Database Errors"]
        )

    st.divider()

    # ---------------------------------------------
    # Additional Analysis Metrics
    # ---------------------------------------------

    st.subheader("Processing Insights")

    high_urgency = (
        results_df["Urgency"] == "High"
    ).sum()

    human_review = (
        results_df["Escalation Decision"] == "Human Review"
    ).sum()

    saved_complaints = (
        results_df["Database Save Status"] == "Saved"
    ).sum()

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "High Urgency",
            int(high_urgency)
        )

    with col2:

        st.metric(
            "Human Review Cases",
            int(human_review)
        )

    with col3:

        st.metric(
            "Saved to Database",
            int(saved_complaints)
        )

    st.divider()

    # ---------------------------------------------
    # Display Complete Results
    # ---------------------------------------------

    st.subheader("Detailed Complaint Results")

    st.dataframe(
        results_df,
        use_container_width=True,
        hide_index=True
    )

    # ---------------------------------------------
    # Display Failed Records
    # ---------------------------------------------

    failed_records = results_df[
        results_df["Processing Status"] == "Failed"
    ]

    if not failed_records.empty:

        st.warning(
            f"{len(failed_records)} complaints "
            "could not be analyzed."
        )

        st.subheader("Prediction Error Details")

        st.dataframe(
            failed_records[
                [
                    "Complaint",
                    "Processing Status",
                    "Error Message"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

    # ---------------------------------------------
    # Display Database Errors
    # ---------------------------------------------

    database_failures = results_df[
        results_df["Database Save Status"] == "Failed"
    ]

    if not database_failures.empty:

        st.warning(
            f"{len(database_failures)} analyzed complaints "
            "could not be saved to the database."
        )

    # ---------------------------------------------
    # Download Batch Results
    # ---------------------------------------------

    st.divider()

    st.subheader("Export Batch Results")

    csv_data = results_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="Download Analysis Results",
        data=csv_data,
        file_name="supportiq_batch_results.csv",
        mime="text/csv",
        use_container_width=True
    )


# =====================================================
# 7. FOOTER
# =====================================================

st.divider()

st.caption(
    "SupportIQ | Batch Intelligence Engine"
)
