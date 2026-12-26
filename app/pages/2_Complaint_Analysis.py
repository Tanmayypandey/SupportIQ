
import streamlit as st
import sys
from pathlib import Path

# Set application path
APP_DIR = Path(__file__).resolve().parents[1]
sys.path.append(str(APP_DIR))

# Import project modules
from database.db import initialize_database, save_complaint
from predict import analyze_complaint

# Initialize SQLite database
initialize_database()

# Page heading
st.title("AI Complaint Analysis")
st.caption("Intelligent classification, confidence scoring and escalation")

st.divider()

# Input section
st.subheader("Customer Complaint")

complaint = st.text_area(
    "Enter the financial complaint",
    placeholder="Describe the customer's financial issue here...",
    height=200
)

analyze_button = st.button(
    "Analyze Complaint",
    type="primary",
    use_container_width=True
)

if analyze_button:

    if complaint.strip():

        with st.spinner("AI is analyzing the complaint..."):
            result = analyze_complaint(complaint)

            # Save analysis result to SQLite
            save_complaint(result)

        st.success("Analysis completed and saved successfully!")

        st.divider()

        # Prediction results
        st.subheader("Prediction Results")

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Predicted Category",
                result["Predicted Category"]
            )

        with col2:
            st.metric(
                "Model Confidence",
                f'{result["Confidence"]}%'
            )

        col3, col4 = st.columns(2)

        with col3:
            st.metric(
                "Urgency Level",
                result["Urgency"]
            )

        with col4:
            st.metric(
                "Escalation Decision",
                result["Escalation Decision"]
            )

        st.divider()

        # Confidence assessment
        confidence = result["Confidence"]

        st.subheader("Confidence Assessment")

        if confidence >= 80:
            st.success("High confidence prediction")

        elif confidence >= 60:
            st.warning("Medium confidence prediction")

        else:
            st.error("Low confidence - Human review recommended")

        st.progress(int(confidence))

        # Original complaint
        with st.expander("View Original Complaint"):
            st.write(complaint)

    else:
        st.warning("Please enter a complaint first.")

st.divider()

st.caption("SupportIQ | Financial Complaint Intelligence")
