
import streamlit as st


def apply_theme():

    st.markdown("""
    <style>

    /* Main application background */
    .stApp {
        background-color: #F4F6FB;
        color: #172033;
    }

    /* Hide default Streamlit header */
    header[data-testid="stHeader"] {
        background-color: transparent;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #172033;
        border-right: 1px solid #26344B;
    }

    section[data-testid="stSidebar"] * {
        color: #E8ECF5 !important;
    }

    /* Main content spacing */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1400px;
    }

    /* Headings */
    h1, h2, h3 {
        color: #172033;
        font-weight: 700;
    }

    /* Metric cards */
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        padding: 20px;
        border-radius: 14px;
        border: 1px solid #E5E9F2;
        box-shadow: 0 3px 12px rgba(30, 41, 59, 0.04);
    }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(90deg, #6254D9, #8173F2);
        color: white;
        border: none;
        border-radius: 9px;
        padding: 0.55rem 1.2rem;
        font-weight: 600;
        transition: 0.2s ease;
    }

    .stButton > button:hover {
        background: #5144C5;
        color: white;
        border: none;
    }

    /* Input fields */
    .stTextArea textarea,
    .stTextInput input {
        background-color: #FFFFFF;
        border-radius: 10px;
        border: 1px solid #DCE2ED;
    }

    /* Dataframes */
    div[data-testid="stDataFrame"] {
        background-color: #FFFFFF;
        border-radius: 12px;
    }

    /* Divider */
    hr {
        border-color: #E2E7F0;
    }

    </style>
    """, unsafe_allow_html=True)
