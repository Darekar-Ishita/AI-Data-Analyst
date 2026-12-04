
import io
from datetime import datetime

import pandas as pd
import streamlit as st

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak
)

from src.ai_engine import generate_insights


# ==========================================================
# 1. PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="Reports | DataPilot AI",
    page_icon="📑",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================================
# 2. THEME
# ==========================================================

try:
    current_theme = st.context.theme.type
except Exception:
    current_theme = "dark"

if current_theme not in ("dark", "light"):
    current_theme = "dark"


# ==========================================================
# 3. CUSTOM CSS
# ==========================================================

st.markdown("""
<style>

[data-testid="stSidebarNav"] {
    display: none !important;
}

[data-testid="stSidebar"] {
    min-width: 260px;
}

.block-container {
    max-width: 1400px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

.page-title {
    font-size: 32px;
    font-weight: 750;
    margin-bottom: 5px;
}

.page-subtitle {
    opacity: 0.7;
    margin-bottom: 25px;
}

.section-title {
    font-size: 20px;
    font-weight: 650;
    margin-top: 25px;
    margin-bottom: 12px;
}

[data-testid="stMetric"] {
    background-color: var(--secondary-background-color);
    border: 1px solid var(--border-color);
    border-radius: 12px;
    padding: 16px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================================
# 4. CUSTOM SIDEBAR
# ==========================================================

with st.sidebar:

    st.markdown(
        '<div style="font-size:24px;font-weight:750;">'
        '📊 DataPilot AI</div>',
        unsafe_allow_html=True
    )

    st.caption("Intelligent Data Analytics Platform")

    st.divider()

    st.markdown("### Navigation")

    st.page_link("app.py", label="Dashboard", icon="🏠")

    st.page_link(
        "pages/1_Data_Explorer.py",
        label="Data Explorer",
        icon="📁"
    )

    st.page_link(
        "pages/2_AI_Chat.py",
        label="AI Analyst Chat",
        icon="🤖"
    )

    st.page_link(
        "pages/3_Visualizations.py",
        label="Visualizations",
        icon="📈"
    )

    st.page_link(
        "pages/4_Reports.py",
        label="Reports",
        icon="📑"
    )

    st.divider()

    st.markdown("### AI Engine")
    st.markdown("🟢 Groq API")
    st.markdown("🟢 DuckDB")
    st.markdown("🟢 Pandas")
    st.markdown("🟢 ReportLab")

    st.divider()

    st.caption("DataPilot AI | Version 1.0")


# ==========================================================
# 5. PAGE HEADER
# ==========================================================

st.markdown(
    '<div class="page-title">📑 Reports</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="page-subtitle">'
    'Generate professional reports and export insights from your dataset.'
    '</div>',
    unsafe_allow_html=True
)


# ==========================================================
# 6. CHECK DATASET
# ==========================================================

df = st.session_state.get("dataframe")

if df is None or not isinstance(df, pd.DataFrame):

    st.warning("No dataset is currently loaded.")

    st.info(
        "Please upload a CSV or Excel dataset from the Dashboard first."
    )

    st.page_link(
        "app.py",
        label="Go to Dashboard",
        icon="🏠"
    )

    st.stop()

if df.empty:

    st.warning("The uploaded dataset contains no records.")
    st.stop()

df = df.copy()

dataset_name = st.session_state.get(
    "dataset_name",
    "Uploaded dataset"
)

generated_at = datetime.now().strftime("%d %B %Y, %I:%M %p")

row_count = len(df)
column_count = len(df.columns)
missing_count = int(df.isna().sum().sum())
duplicate_count = int(df.duplicated().sum())

numeric_df = df.select_dtypes(include="number")
categorical_columns = df.select_dtypes(
    exclude="number"
).columns.tolist()


# ==========================================================
# 7. REPORT OVERVIEW
# ==========================================================

st.markdown(
    '<div class="section-title">Report Overview</div>',
    unsafe_allow_html=True
)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Records", f"{row_count:,}")
col2.metric("Total Columns", f"{column_count:,}")
col3.metric("Missing Values", f"{missing_count:,}")
col4.metric("Duplicate Rows", f"{duplicate_count:,}")

st.caption(f"Dataset: {dataset_name}")
st.caption(f"Report generated: {generated_at}")

st.divider()


# ==========================================================
# 8. DATA QUALITY REPORT
# ==========================================================

st.markdown(
    '<div class="section-title">Data Quality Analysis</div>',
    unsafe_allow_html=True
)

quality_col1, quality_col2 = st.columns(2)

with quality_col1:

    st.markdown("**Missing Values by Column**")

    missing_df = pd.DataFrame({
        "Column": df.columns,
        "Missing Values": df.isna().sum().values,
        "Missing Percentage": (
            df.isna().mean().values * 100
        ).round(2)
    })

    missing_df = missing_df[
        missing_df["Missing Values"] > 0
    ]

    if missing_df.empty:

        st.success("No missing values found.")

    else:

        st.dataframe(
            missing_df,
            use_container_width=True,
            hide_index=True
        )

with quality_col2:

    st.markdown("**Duplicate Records**")

    if duplicate_count == 0:

        st.success("No duplicate records found.")

    else:

        st.warning(
            f"{duplicate_count} duplicate rows detected."
        )

        if st.checkbox("Show duplicate records"):

            st.dataframe(
                df[df.duplicated(keep=False)],
                use_container_width=True,
                hide_index=True
            )


# ==========================================================
# 9. STATISTICAL SUMMARY
# ==========================================================

st.markdown(
    '<div class="section-title">Statistical Summary</div>',
    unsafe_allow_html=True
)

if not numeric_df.empty:

    statistics_df = numeric_df.describe().T.reset_index()

    statistics_df = statistics_df.rename(
        columns={"index": "Column"}
    )

    st.dataframe(
        statistics_df,
        use_container_width=True,
        hide_index=True
    )

else:

    statistics_df = pd.DataFrame()

    st.info(
        "No numeric columns are available for statistical analysis."
    )


# ==========================================================
# 10. COLUMN PROFILE
# ==========================================================

st.markdown(
    '<div class="section-title">Column Profile</div>',
    unsafe_allow_html=True
)

profile_df = pd.DataFrame({
    "Column": df.columns,
    "Data Type": df.dtypes.astype(str).values,
    "Non-null Values": df.notna().sum().values,
    "Missing Values": df.isna().sum().values,
    "Unique Values": df.nunique().values
})

st.dataframe(
    profile_df,
    use_container_width=True,
    hide_index=True
)


# ==========================================================
# 11. AI EXECUTIVE SUMMARY
# ==========================================================

st.divider()

st.markdown(
    '<div class="section-title">AI Executive Summary</div>',
    unsafe_allow_html=True
)

st.caption(
    "Generate a natural-language summary of the dataset using Groq AI."
)

if "report_ai_summary" not in st.session_state:
    st.session_state["report_ai_summary"] = None

if st.button(
    "✨ Generate AI Executive Summary",
    use_container_width=True
):

    try:

        with st.spinner("Groq AI is analyzing your dataset..."):

            summary_parts = [
                f"Dataset name: {dataset_name}",
                f"Rows: {row_count}",
                f"Columns: {column_count}",
                f"Missing values: {missing_count}",
                f"Duplicate rows: {duplicate_count}",
                f"Column names: {', '.join(map(str, df.columns))}",
                f"Data types:\n{df.dtypes.to_string()}",
                f"Missing values by column:\n{df.isna().sum().to_string()}",
            ]

            if not numeric_df.empty:

                summary_parts.append(
                    "Numeric statistics:\n"
                    + numeric_df.describe().to_string()
                )

            if categorical_columns:

                categorical_summary = []

                for column in categorical_columns[:10]:

                    top_values = (
                        df[column]
                        .astype(str)
                        .value_counts()
                        .head(5)
                        .to_string()
                    )

                    categorical_summary.append(
                        f"{column}:\n{top_values}"
                    )

                summary_parts.append(
                    "Categorical summaries:\n"
                    + "\n\n".join(categorical_summary)
                )

            analysis_context = "\n\n".join(summary_parts)

            insight = generate_insights(
                question=(
                    "Create a professional executive summary of this "
                    "dataset. Include important statistical observations, "
                    "data quality issues, patterns and recommendations. "
                    "Do not invent facts or claim correlations without evidence."
                ),
                results=analysis_context
            )

            st.session_state["report_ai_summary"] = insight

    except Exception as error:

        st.error("Unable to generate the AI executive summary.")

        with st.expander("Technical error details"):
            st.code(str(error))


if st.session_state["report_ai_summary"]:

    st.markdown("### Executive Summary")

    st.markdown(
        st.session_state["report_ai_summary"]
    )


# ==========================================================
# 12. BUILD PDF REPORT
# ==========================================================

def create_pdf_report():

    buffer = io.BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=22,
        leading=28,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#243B53"),
        spaceAfter=12
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=13,
        leading=18,
        textColor=colors.HexColor("#245B83"),
        spaceBefore=12,
        spaceAfter=8
    )

    body_style = ParagraphStyle(
        "ReportBody",
        parent=styles["BodyText"],
        fontSize=9,
        leading=13,
        spaceAfter=6
    )

    story = []

    story.append(
        Paragraph("DataPilot AI", title_style)
    )

    story.append(
        Paragraph("Dataset Analysis Report", styles["Heading2"])
    )

    story.append(
        Paragraph(
            f"<b>Dataset:</b> {dataset_name}",
            body_style
        )
    )

    story.append(
        Paragraph(
            f"<b>Generated:</b> {generated_at}",
            body_style
        )
    )

    story.append(Spacer(1, 10))

    # Overview

    story.append(
        Paragraph("1. Dataset Overview", heading_style)
    )

    overview_data = [
        ["Metric", "Value"],
        ["Total Records", str(row_count)],
        ["Total Columns", str(column_count)],
        ["Missing Values", str(missing_count)],
        ["Duplicate Rows", str(duplicate_count)]
    ]

    overview_table = Table(
        overview_data,
        colWidths=[75 * mm, 75 * mm]
    )

    overview_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#245B83")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 7),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
    ]))

    story.append(overview_table)

    # Data quality

    story.append(
        Paragraph("2. Data Quality", heading_style)
    )

    if missing_df.empty:

        story.append(
            Paragraph("No missing values detected.", body_style)
        )

    else:

        quality_data = [
            ["Column", "Missing", "Percentage"]
        ]

        for _, row in missing_df.iterrows():

            quality_data.append([
                str(row["Column"]),
                str(row["Missing Values"]),
                f'{row["Missing Percentage"]:.2f}%'
            ])

        quality_table = Table(
            quality_data,
            repeatRows=1
        )

        quality_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#245B83")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 6)
        ]))

        story.append(quality_table)

    story.append(
        Paragraph(
            f"Total duplicate rows detected: {duplicate_count}",
            body_style
        )
    )

    # Statistics

    story.append(
        Paragraph("3. Statistical Summary", heading_style)
    )

    if not numeric_df.empty:

        stats_data = [
            ["Column", "Mean", "Min", "Max", "Std Dev"]
        ]

        for column in numeric_df.columns:

            series = numeric_df[column]

            stats_data.append([
                str(column)[:25],
                f"{series.mean():.2f}" if series.notna().any() else "N/A",
                f"{series.min():.2f}" if series.notna().any() else "N/A",
                f"{series.max():.2f}" if series.notna().any() else "N/A",
                f"{series.std():.2f}" if series.notna().sum() > 1 else "N/A"
            ])

        stats_table = Table(
            stats_data,
            repeatRows=1
        )

        stats_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#245B83")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 5),
            ("FONTSIZE", (0, 0), (-1, -1), 8)
        ]))

        story.append(stats_table)

    else:

        story.append(
            Paragraph(
                "No numeric columns were available.",
                body_style
            )
        )

    # AI summary

    if st.session_state.get("report_ai_summary"):

        story.append(
            Paragraph("4. AI Executive Summary", heading_style)
        )

        safe_summary = (
            st.session_state["report_ai_summary"]
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace("\n", "<br/>")
        )

        story.append(
            Paragraph(safe_summary, body_style)
        )

    # Column profile

    story.append(PageBreak())

    story.append(
        Paragraph("5. Column Profile", heading_style)
    )

    profile_data = [
        ["Column", "Data Type", "Missing", "Unique"]
    ]

    for _, row in profile_df.iterrows():

        profile_data.append([
            str(row["Column"])[:25],
            str(row["Data Type"])[:18],
            str(row["Missing Values"]),
            str(row["Unique Values"])
        ])

    profile_table = Table(
        profile_data,
        repeatRows=1
    )

    profile_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#245B83")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 5),
        ("FONTSIZE", (0, 0), (-1, -1), 8)
    ]))

    story.append(profile_table)

    # Dataset preview

    story.append(
        Paragraph("6. Dataset Preview (First 10 Rows)", heading_style)
    )

    preview = df.head(10).copy()

    preview_data = [
        [str(column)[:18] for column in preview.columns]
    ]

    for _, row in preview.iterrows():

        preview_data.append([
            str(value)[:25]
            for value in row.tolist()
        ])

    preview_table = Table(
        preview_data,
        repeatRows=1
    )

    preview_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#245B83")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 4),
        ("FONTSIZE", (0, 0), (-1, -1), 6)
    ]))

    story.append(preview_table)

    def add_page_number(canvas, doc):

        canvas.saveState()

        canvas.setFont("Helvetica", 8)

        canvas.setFillColor(colors.grey)

        canvas.drawRightString(
            A4[0] - 18 * mm,
            10 * mm,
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


# ==========================================================
# 13. EXPORT REPORTS
# ==========================================================

st.divider()

st.markdown(
    '<div class="section-title">Download Reports</div>',
    unsafe_allow_html=True
)

download_col1, download_col2, download_col3 = st.columns(3)


# PDF

with download_col1:

    try:

        pdf_data = create_pdf_report()

        st.download_button(
            "📄 Download PDF Report",
            data=pdf_data,
            file_name="DataPilot_Analysis_Report.pdf",
            mime="application/pdf",
            use_container_width=True
        )

    except Exception as error:

        st.error("PDF report generation failed.")

        with st.expander("Technical error details"):
            st.code(str(error))


# Excel

with download_col2:

    excel_buffer = io.BytesIO()

    with pd.ExcelWriter(
        excel_buffer,
        engine="openpyxl"
    ) as writer:

        df.to_excel(
            writer,
            sheet_name="Dataset",
            index=False
        )

        profile_df.to_excel(
            writer,
            sheet_name="Column Profile",
            index=False
        )

        missing_df.to_excel(
            writer,
            sheet_name="Missing Values",
            index=False
        )

        if not statistics_df.empty:

            statistics_df.to_excel(
                writer,
                sheet_name="Statistics",
                index=False
            )

        overview_df = pd.DataFrame({
            "Metric": [
                "Dataset",
                "Total Records",
                "Total Columns",
                "Missing Values",
                "Duplicate Rows",
                "Generated At"
            ],
            "Value": [
                dataset_name,
                row_count,
                column_count,
                missing_count,
                duplicate_count,
                generated_at
            ]
        })

        overview_df.to_excel(
            writer,
            sheet_name="Overview",
            index=False
        )

        if st.session_state.get("report_ai_summary"):

            pd.DataFrame({
                "AI Executive Summary": [
                    st.session_state["report_ai_summary"]
                ]
            }).to_excel(
                writer,
                sheet_name="AI Summary",
                index=False
            )

    with download_col2:

        st.download_button(
            "📊 Download Excel Report",
            data=excel_buffer.getvalue(),
            file_name="DataPilot_Analysis_Report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )


# CSV

with download_col3:

    csv_data = df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "📥 Download Dataset CSV",
        data=csv_data,
        file_name="DataPilot_Dataset.csv",
        mime="text/csv",
        use_container_width=True
    )


# ==========================================================
# 14. FOOTER
# ==========================================================

st.divider()

st.caption(
    "DataPilot AI | Reports | Powered by Pandas, Groq and ReportLab"
)
