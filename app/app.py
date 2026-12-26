
import streamlit as st
import sys
from pathlib import Path

# --------------------------------
# 1. Application Path
# --------------------------------

APP_DIR = Path(__file__).resolve().parent
sys.path.append(str(APP_DIR))

# --------------------------------
# 2. Import Theme
# --------------------------------

from components.theme import apply_theme

# --------------------------------
# 3. Page Configuration
# --------------------------------

st.set_page_config(
    page_title="SupportIQ | AI Complaint Intelligence",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------
# 4. Apply Custom Theme
# --------------------------------

apply_theme()

# --------------------------------
# 5. Sidebar Branding
# --------------------------------

with st.sidebar:
    st.markdown("# 🤖 SupportIQ")
    st.caption("AI Complaint Intelligence")
    st.divider()

    st.markdown("### Workspace")
    st.caption("Financial Complaint Analysis Platform")
    st.divider()

# --------------------------------
# 6. Navigation Pages
# --------------------------------

overview = st.Page(
    "pages/1_Overview.py",
    title="Overview Dashboard",
    icon=":material/dashboard:",
    default=True
)

analysis = st.Page(
    "pages/2_Complaint_Analysis.py",
    title="Complaint Analysis",
    icon=":material/psychology:"
)

batch = st.Page(
    "pages/3_Batch_Processing.py",
    title="Batch Processing",
    icon=":material/upload_file:"
)

history = st.Page(
    "pages/4_Complaint_History.py",
    title="Complaint History",
    icon=":material/history:"
)

review = st.Page(
    "pages/5_Human_Review.py",
    title="Human Review Center",
    icon=":material/fact_check:"
)

analytics = st.Page(
    "pages/6_Advanced_Analytics.py",
    title="Advanced Analytics",
    icon=":material/analytics:"
)

reports = st.Page(
    "pages/7_Report_Generation.py",
    title="Report Generation",
    icon=":material/description:"
)

# --------------------------------
# 7. Navigation Setup
# --------------------------------

navigation = st.navigation({
    "WORKSPACE": [
        overview,
        analysis,
        batch,
        history
    ],
    "INTELLIGENCE": [
        review,
        analytics,
        reports
    ]
})

# --------------------------------
# 8. Run Application
# --------------------------------

navigation.run()
