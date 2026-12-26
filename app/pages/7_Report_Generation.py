
import streamlit as st
import sys
import pandas as pd
from pathlib import Path
from io import BytesIO
from datetime import datetime

# ---------------------------------------------
# 1. Application Path and Database Import
# ---------------------------------------------

APP_DIR = Path(__file__).resolve().parents[1]
sys.path.append(str(APP_DIR))

from database.db import initialize_database, get_all_complaints

# ---------------------------------------------
# 2. PDF Libraries
# ---------------------------------------------

try:
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle,
        PageBreak
    )

    PDF_AVAILABLE = True

except ImportError:
    PDF_AVAILABLE = False


# ---------------------------------------------
# 3. Page Configuration
# ---------------------------------------------

st.set_page_config(
    page_title="Report Generation | SupportIQ",
    page_icon="📄",
    layout="wide"
)


# ---------------------------------------------
# 4. Constants
# ---------------------------------------------

REPORT_COLUMNS = [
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

REQUIRED_COLUMNS = [
    "ID",
    "Complaint",
    "Predicted Category",
    "Confidence",
    "Urgency",
    "Escalation Decision",
    "Status",
    "Created At"
]


# ---------------------------------------------
# 5. Helper Functions
# ---------------------------------------------

def format_value(value, default="Not Available"):
    """Safely format missing values."""

    if pd.isna(value):
        return default

    value = str(value).strip()

    if not value or value.lower() == "nan":
        return default

    return value


def format_confidence(value):
    """Format confidence percentage."""

    try:
        value = float(value)

        if pd.isna(value):
            return "Not Available"

        return f"{value:.2f}%"

    except (ValueError, TypeError):
        return "Not Available"


def prepare_dataframe(records):
    """Convert database records into a clean DataFrame."""

    if records is None:
        return pd.DataFrame(columns=REPORT_COLUMNS)

    if isinstance(records, pd.DataFrame):
        df = records.copy()

    else:
        df = pd.DataFrame(records, columns=REPORT_COLUMNS)

    for column in REPORT_COLUMNS:
        if column not in df.columns:
            df[column] = None

    df = df[REPORT_COLUMNS].copy()

    df["Confidence"] = pd.to_numeric(
        df["Confidence"],
        errors="coerce"
    )

    df["ID"] = pd.to_numeric(
        df["ID"],
        errors="coerce"
    )

    df["ID"] = df["ID"].astype("Int64")

    return df


def calculate_statistics(df):
    """Calculate report statistics."""

    if df.empty:
        return {
            "total": 0,
            "categories": 0,
            "high_urgency": 0,
            "medium_urgency": 0,
            "low_urgency": 0,
            "pending": 0,
            "resolved": 0,
            "critical_priority": 0,
            "average_confidence": 0
        }

    return {
        "total": len(df),

        "categories": df["Predicted Category"]
        .nunique(),

        "high_urgency": (
            df["Urgency"] == "High"
        ).sum(),

        "medium_urgency": (
            df["Urgency"] == "Medium"
        ).sum(),

        "low_urgency": (
            df["Urgency"] == "Low"
        ).sum(),

        "pending": (
            df["Status"] == "Pending"
        ).sum(),

        "resolved": (
            df["Status"] == "Resolved"
        ).sum(),

        "critical_priority": (
            df["Review Priority"] == "Critical"
        ).sum(),

        "average_confidence": (
            df["Confidence"].mean()
            if df["Confidence"].notna().any()
            else 0
        )
    }


def create_category_summary(df):

    if df.empty:
        return pd.DataFrame()

    return (
        df.groupby("Predicted Category")
        .agg(
            Total_Complaints=("ID", "count"),
            Average_Confidence=("Confidence", "mean")
        )
        .reset_index()
        .sort_values(
            "Total_Complaints",
            ascending=False
        )
    )


def create_urgency_summary(df):

    if df.empty:
        return pd.DataFrame()

    summary = (
        df["Urgency"]
        .value_counts()
        .rename_axis("Urgency")
        .reset_index(name="Total Complaints")
    )

    return summary


def create_priority_summary(df):

    if df.empty:
        return pd.DataFrame()

    return (
        df["Review Priority"]
        .value_counts()
        .rename_axis("Review Priority")
        .reset_index(name="Total Complaints")
    )


def create_escalation_summary(df):

    if df.empty:
        return pd.DataFrame()

    return (
        df["Escalation Decision"]
        .value_counts()
        .rename_axis("Escalation Decision")
        .reset_index(name="Total Complaints")
    )


# ---------------------------------------------
# 6. Business Insights
# ---------------------------------------------

def generate_business_insights(df):

    if df.empty:
        return ["No complaint data available."]

    stats = calculate_statistics(df)

    insights = []

    insights.append(
        f"Total complaints analyzed: {stats['total']}."
    )

    insights.append(
        f"High urgency complaints: {stats['high_urgency']}."
    )

    insights.append(
        f"Pending complaints: {stats['pending']}."
    )

    insights.append(
        f"Resolved complaints: {stats['resolved']}."
    )

    insights.append(
        f"Critical review priority complaints: "
        f"{stats['critical_priority']}."
    )

    if stats["categories"] > 0:

        category_counts = (
            df["Predicted Category"]
            .value_counts()
        )

        top_category = category_counts.index[0]

        insights.append(
            f"Most frequently predicted category: "
            f"{top_category} "
            f"({category_counts.iloc[0]} complaints)."
        )

    insights.append(
        f"Average model confidence: "
        f"{stats['average_confidence']:.2f}%."
    )

    insights.append(
        "Urgency, escalation and review priority "
        "are determined using rule-based logic."
    )

    return insights


# ---------------------------------------------
# 7. PDF Formatting Helpers
# ---------------------------------------------

def pdf_paragraph(text, style):

    safe_text = (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace("\n", "<br/>")
    )

    return Paragraph(safe_text, style)


def create_pdf_report(
    df,
    report_title,
    report_type
):
    """Generate a professional PDF report."""

    if not PDF_AVAILABLE:
        raise RuntimeError(
            "ReportLab is not installed. "
            "Install it using: pip install reportlab"
        )

    buffer = BytesIO()

    page_size = (
        landscape(A4)
        if report_type in ["Batch Report", "Analytics Report"]
        else A4
    )

    document = SimpleDocTemplate(
        buffer,
        pagesize=page_size,
        rightMargin=35,
        leftMargin=35,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "SupportIQTitle",
        parent=styles["Title"],
        fontSize=21,
        leading=26,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#17365D"),
        spaceAfter=10
    )

    subtitle_style = ParagraphStyle(
        "SupportIQSubtitle",
        parent=styles["Normal"],
        fontSize=9,
        alignment=TA_CENTER,
        textColor=colors.grey,
        spaceAfter=15
    )

    heading_style = ParagraphStyle(
        "SupportIQHeading",
        parent=styles["Heading2"],
        fontSize=13,
        leading=17,
        textColor=colors.HexColor("#17365D"),
        spaceBefore=12,
        spaceAfter=8
    )

    body_style = ParagraphStyle(
        "SupportIQBody",
        parent=styles["BodyText"],
        fontSize=8,
        leading=11,
        alignment=TA_LEFT
    )

    small_style = ParagraphStyle(
        "SupportIQSmall",
        parent=styles["BodyText"],
        fontSize=7,
        leading=9
    )

    story = []

    # Header

    story.append(
        Paragraph("SUPPORTIQ", title_style)
    )

    story.append(
        Paragraph(
            "AI-Powered Financial Complaint Intelligence",
            subtitle_style
        )
    )

    story.append(
        Paragraph(report_title, heading_style)
    )

    story.append(
        Paragraph(
            f"Report Type: {report_type}<br/>"
            f"Generated On: {datetime.now().strftime('%d %B %Y, %I:%M %p')}<br/>"
            f"Total Complaints: {len(df)}",
            body_style
        )
    )

    story.append(Spacer(1, 12))

    # Statistics

    story.append(
        Paragraph("1. Report Overview", heading_style)
    )

    stats = calculate_statistics(df)

    stats_data = [
        ["Metric", "Value"],
        ["Total Complaints", str(stats["total"])],
        ["Unique Categories", str(stats["categories"])],
        ["High Urgency", str(stats["high_urgency"])],
        ["Medium Urgency", str(stats["medium_urgency"])],
        ["Low Urgency", str(stats["low_urgency"])],
        ["Pending Complaints", str(stats["pending"])],
        ["Resolved Complaints", str(stats["resolved"])],
        ["Critical Priority", str(stats["critical_priority"])],
        [
            "Average Confidence",
            f"{stats['average_confidence']:.2f}%"
        ]
    ]

    stats_table = Table(
        stats_data,
        colWidths=[230, 130]
    )

    stats_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#17365D")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
            ("PADDING", (0, 0), (-1, -1), 7),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("VALIGN", (0, 0), (-1, -1), "TOP")
        ])
    )

    story.append(stats_table)

    # Category analysis

    story.append(
        Paragraph("2. Category Analysis", heading_style)
    )

    category_summary = create_category_summary(df)

    if not category_summary.empty:

        category_data = [
            [
                "Category",
                "Total Complaints",
                "Average Confidence"
            ]
        ]

        for _, row in category_summary.iterrows():

            category_data.append([
                str(row["Predicted Category"]),
                str(row["Total_Complaints"]),
                format_confidence(row["Average_Confidence"])
            ])

        category_table = Table(
            category_data,
            repeatRows=1
        )

        category_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0),
                 colors.HexColor("#24527A")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
                ("FONTSIZE", (0, 0), (-1, -1), 7),
                ("PADDING", (0, 0), (-1, -1), 6),
                ("VALIGN", (0, 0), (-1, -1), "TOP")
            ])
        )

        story.append(category_table)

    else:
        story.append(
            Paragraph("No category information available.", body_style)
        )

    # Urgency and priority

    story.append(
        Paragraph("3. Urgency and Review Priority", heading_style)
    )

    urgency_summary = create_urgency_summary(df)
    priority_summary = create_priority_summary(df)

    combined_data = [
        ["Urgency", "Complaints", "Review Priority", "Complaints"]
    ]

    max_rows = max(
        len(urgency_summary),
        len(priority_summary)
    )

    for index in range(max_rows):

        urgency_name = ""
        urgency_count = ""

        priority_name = ""
        priority_count = ""

        if index < len(urgency_summary):
            urgency_name = str(
                urgency_summary.iloc[index]["Urgency"]
            )
            urgency_count = str(
                urgency_summary.iloc[index]["Total Complaints"]
            )

        if index < len(priority_summary):
            priority_name = str(
                priority_summary.iloc[index]["Review Priority"]
            )
            priority_count = str(
                priority_summary.iloc[index]["Total Complaints"]
            )

        combined_data.append([
            urgency_name,
            urgency_count,
            priority_name,
            priority_count
        ])

    combined_table = Table(
        combined_data,
        repeatRows=1
    )

    combined_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#24527A")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("PADDING", (0, 0), (-1, -1), 6)
        ])
    )

    story.append(combined_table)

    # Business insights

    story.append(
        Paragraph("4. Business Insights", heading_style)
    )

    for insight in generate_business_insights(df):

        story.append(
            Paragraph(
                f"• {insight}",
                body_style
            )
        )

        story.append(Spacer(1, 4))

    # Complaint details

    story.append(
        Paragraph("5. Complaint Details", heading_style)
    )

    if report_type == "Individual Complaint Report":

        selected_columns = [
            "ID",
            "Complaint",
            "Predicted Category",
            "Confidence",
            "Confidence Level",
            "Urgency",
            "Escalation Decision",
            "Review Priority",
            "Status",
            "Review Reason"
        ]

    else:

        selected_columns = [
            "ID",
            "Predicted Category",
            "Confidence",
            "Urgency",
            "Escalation Decision",
            "Review Priority",
            "Status",
            "Created At"
        ]

    table_data = [
        selected_columns
    ]

    for _, row in df.iterrows():

        table_row = []

        for column in selected_columns:

            value = row[column]

            if column == "Confidence":
                value = format_confidence(value)

            else:
                value = format_value(value)

            table_row.append(
                pdf_paragraph(value, small_style)
            )

        table_data.append(table_row)

    available_width = page_size[0] - 70

    column_width = available_width / len(selected_columns)

    details_table = Table(
        table_data,
        colWidths=[column_width] * len(selected_columns),
        repeatRows=1
    )

    details_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#17365D")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.35, colors.lightgrey),
            ("FONTSIZE", (0, 0), (-1, -1), 6),
            ("PADDING", (0, 0), (-1, -1), 5),
            ("VALIGN", (0, 0), (-1, -1), "TOP")
        ])
    )

    story.append(details_table)

    # Methodology note

    story.append(Spacer(1, 15))

    story.append(
        Paragraph(
            "Methodology Note: Complaint categories are predicted "
            "using the trained Logistic Regression model. Confidence "
            "represents the model's predicted class probability and "
            "is not a calibrated guarantee of correctness. Urgency, "
            "escalation and review priority are determined through "
            "rule-based logic.",
            small_style
        )
    )

    def add_page_number(canvas, doc):

        canvas.saveState()

        canvas.setFont("Helvetica", 8)

        canvas.setFillColor(colors.grey)

        canvas.drawString(
            35,
            20,
            "SupportIQ | AI Complaint Intelligence"
        )

        canvas.drawRightString(
            page_size[0] - 35,
            20,
            f"Page {doc.page}"
        )

        canvas.restoreState()

    document.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number
    )

    buffer.seek(0)

    return buffer.getvalue()


# ---------------------------------------------
# 8. Load Database Records
# ---------------------------------------------

st.title("📄 Report Generation")

st.caption(
    "Generate individual, batch and analytics reports "
    "from SupportIQ complaint records."
)

st.divider()

try:

    initialize_database()

    records = get_all_complaints()

    df = prepare_dataframe(records)

except Exception as error:

    st.error(
        f"Unable to load complaint records: {error}"
    )

    st.stop()


# ---------------------------------------------
# 9. Database Overview
# ---------------------------------------------

if df.empty:

    st.warning(
        "No complaint records found in the database. "
        "Analyze or upload complaints before generating reports."
    )

    st.stop()

stats = calculate_statistics(df)

st.subheader("📊 Report Center Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Complaints",
    stats["total"]
)

col2.metric(
    "Categories",
    stats["categories"]
)

col3.metric(
    "High Urgency",
    stats["high_urgency"]
)

col4.metric(
    "Critical Priority",
    stats["critical_priority"]
)

st.divider()


# ---------------------------------------------
# 10. Report Type Selection
# ---------------------------------------------

st.subheader("⚙️ Configure Your Report")

report_type = st.selectbox(
    "Select Report Type",
    [
        "Individual Complaint Report",
        "Batch Complaint Report",
        "Analytics Report"
    ]
)


# ---------------------------------------------
# 11. Individual Complaint Report
# ---------------------------------------------

if report_type == "Individual Complaint Report":

    st.subheader("📋 Individual Complaint Report")

    complaint_ids = (
        df["ID"]
        .dropna()
        .astype(int)
        .tolist()
    )

    selected_id = st.selectbox(
        "Select Complaint ID",
        complaint_ids
    )

    selected_df = df[
        df["ID"] == selected_id
    ].copy()

    if not selected_df.empty:

        complaint = selected_df.iloc[0]

        st.markdown("### Complaint Information")

        st.write(
            format_value(complaint["Complaint"])
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Predicted Category",
            format_value(
                complaint["Predicted Category"]
            )
        )

        col2.metric(
            "Confidence",
            format_confidence(
                complaint["Confidence"]
            )
        )

        col3.metric(
            "Urgency",
            format_value(
                complaint["Urgency"]
            )
        )

        st.markdown("### Prediction and Review Details")

        details = {
            "Complaint ID": selected_id,
            "Predicted Category": complaint["Predicted Category"],
            "Confidence": format_confidence(
                complaint["Confidence"]
            ),
            "Confidence Level": complaint["Confidence Level"],
            "Confidence Explanation": complaint[
                "Confidence Explanation"
            ],
            "Urgency": complaint["Urgency"],
            "Escalation Decision": complaint[
                "Escalation Decision"
            ],
            "Review Priority": complaint["Review Priority"],
            "Review Reason": complaint["Review Reason"],
            "Current Status": complaint["Status"],
            "Created At": complaint["Created At"]
        }

        details_df = pd.DataFrame(
            list(details.items()),
            columns=["Field", "Value"]
        )

        st.dataframe(
            details_df,
            use_container_width=True,
            hide_index=True
        )


# ---------------------------------------------
# 12. Batch Complaint Report
# ---------------------------------------------

elif report_type == "Batch Complaint Report":

    st.subheader("📦 Batch Complaint Report")

    complaint_ids = (
        df["ID"]
        .dropna()
        .astype(int)
        .tolist()
    )

    selected_ids = st.multiselect(
        "Select Complaint IDs",
        complaint_ids,
        default=complaint_ids[:min(5, len(complaint_ids))]
    )

    selected_df = df[
        df["ID"].isin(selected_ids)
    ].copy()

    if not selected_df.empty:

        batch_stats = calculate_statistics(selected_df)

        st.markdown("### Batch Summary")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Selected Complaints",
            batch_stats["total"]
        )

        col2.metric(
            "High Urgency",
            batch_stats["high_urgency"]
        )

        col3.metric(
            "Pending",
            batch_stats["pending"]
        )

        col4.metric(
            "Average Confidence",
            f"{batch_stats['average_confidence']:.2f}%"
        )

        st.markdown("### Category-wise Distribution")

        category_summary = create_category_summary(
            selected_df
        )

        st.dataframe(
            category_summary,
            use_container_width=True,
            hide_index=True
        )

        st.markdown("### Urgency Distribution")

        urgency_summary = create_urgency_summary(
            selected_df
        )

        st.bar_chart(
            urgency_summary.set_index("Urgency")
        )

        st.markdown("### Selected Complaint Records")

        st.dataframe(
            selected_df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "Select at least one complaint to view the batch report."
        )


# ---------------------------------------------
# 13. Analytics and Summary Report
# ---------------------------------------------

elif report_type == "Analytics Report":

    st.subheader("📈 Analytics and Summary Report")

    st.markdown("### Overall Performance")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Complaints",
        stats["total"]
    )

    col2.metric(
        "Average Confidence",
        f"{stats['average_confidence']:.2f}%"
    )

    col3.metric(
        "Resolved",
        stats["resolved"]
    )

    col4.metric(
        "Pending",
        stats["pending"]
    )

    # Category Analysis

    st.markdown("### Category Distribution")

    category_summary = create_category_summary(df)

    st.dataframe(
        category_summary,
        use_container_width=True,
        hide_index=True
    )

    if not category_summary.empty:

        st.bar_chart(
            category_summary.set_index(
                "Predicted Category"
            )["Total_Complaints"]
        )

    # Urgency Analysis

    st.markdown("### Urgency Analysis")

    urgency_summary = create_urgency_summary(df)

    st.dataframe(
        urgency_summary,
        use_container_width=True,
        hide_index=True
    )

    if not urgency_summary.empty:

        st.bar_chart(
            urgency_summary.set_index("Urgency")
        )

    # Review Priority Analysis

    st.markdown("### Review Priority Analysis")

    priority_summary = create_priority_summary(df)

    st.dataframe(
        priority_summary,
        use_container_width=True,
        hide_index=True
    )

    if not priority_summary.empty:

        st.bar_chart(
            priority_summary.set_index("Review Priority")
        )

    # Escalation Analysis

    st.markdown("### Escalation Analysis")

    escalation_summary = create_escalation_summary(df)

    st.dataframe(
        escalation_summary,
        use_container_width=True,
        hide_index=True
    )

    if not escalation_summary.empty:

        st.bar_chart(
            escalation_summary.set_index(
                "Escalation Decision"
            )
        )

    # Confidence Analysis

    st.markdown("### Confidence Analysis")

    valid_confidence = df[
        df["Confidence"].notna()
    ]

    if not valid_confidence.empty:

        st.metric(
            "Average Confidence",
            f"{valid_confidence['Confidence'].mean():.2f}%"
        )

        confidence_distribution = pd.cut(
            valid_confidence["Confidence"],
            bins=[-0.01, 60, 80, 100],
            labels=[
                "Low Confidence",
                "Medium Confidence",
                "High Confidence"
            ]
        ).value_counts().reindex(
            [
                "Low Confidence",
                "Medium Confidence",
                "High Confidence"
            ],
            fill_value=0
        )

        st.bar_chart(confidence_distribution)

    else:

        st.info("No valid confidence scores available.")

    # Business Insights

    st.markdown("### 💡 Business Insights")

    for insight in generate_business_insights(df):

        st.write(f"• {insight}")

    # Methodology

    st.info(
        "The complaint category is predicted by the trained "
        "Logistic Regression model. Confidence is the model's "
        "predicted class probability. Urgency, escalation and "
        "review priority are determined through rule-based logic."
    )


# ---------------------------------------------
# 14. PDF Report Generation and Download
# ---------------------------------------------

st.divider()

st.subheader("📥 Export Professional PDF Report")

if report_type == "Individual Complaint Report":

    export_df = selected_df

elif report_type == "Batch Complaint Report":

    export_df = selected_df

else:

    export_df = df.copy()


if export_df.empty:

    st.warning(
        "No records available for PDF generation."
    )

else:

    st.caption(
        f"Your report will contain {len(export_df)} complaint record(s)."
    )

    if not PDF_AVAILABLE:

        st.error(
            "PDF library is missing. Install ReportLab using "
            "the command shown below."
        )

        st.code(
            "pip install reportlab",
            language="powershell"
        )

    else:

        if st.button(
            "Generate PDF Report",
            type="primary",
            use_container_width=True
        ):

            try:

                pdf_bytes = create_pdf_report(
                    export_df,
                    report_title=report_type,
                    report_type=report_type
                )

                st.session_state["supportiq_pdf"] = pdf_bytes

                st.session_state["supportiq_pdf_name"] = (
                    f"SupportIQ_{report_type.replace(' ', '_')}_"
                    f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
                )

                st.success(
                    "Your PDF report has been generated successfully."
                )

            except Exception as error:

                st.error(
                    f"PDF generation failed: {error}"
                )

        if "supportiq_pdf" in st.session_state:

            st.download_button(
                label="⬇️ Download PDF Report",
                data=st.session_state["supportiq_pdf"],
                file_name=st.session_state[
                    "supportiq_pdf_name"
                ],
                mime="application/pdf",
                use_container_width=True
            )


# ---------------------------------------------
# 15. CSV Export
# ---------------------------------------------

st.divider()

st.subheader("📊 Export Report Data as CSV")

if not export_df.empty:

    csv_data = export_df.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="Download CSV Report",
        data=csv_data,
        file_name=(
            f"SupportIQ_{report_type.replace(' ', '_')}.csv"
        ),
        mime="text/csv",
        use_container_width=True
    )


# ---------------------------------------------
# 16. Footer
# ---------------------------------------------

st.divider()

st.caption(
    "SupportIQ | AI-Powered Financial Complaint Intelligence"
)
