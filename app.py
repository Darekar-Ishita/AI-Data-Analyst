
import hashlib

import pandas as pd
import plotly.express as px
import streamlit as st

from src.data_loader import load_dataset
from src.database import load_dataframe


# ==========================================================
# 1. PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="DataPilot AI | Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================================
# 2. THEME CONFIGURATION
# ==========================================================

current_theme = st.get_option("theme.base") or "dark"

if current_theme == "dark":
    COLORS = {
        "background": "#0B1120",
        "secondary": "#151F32",
        "text": "#F1F5F9",
        "muted": "#94A3B8",
        "border": "#263247",
        "accent": "#3B82F6",
    }
    PLOTLY_TEMPLATE = "plotly_dark"

else:
    COLORS = {
        "background": "#F5F7FB",
        "secondary": "#FFFFFF",
        "text": "#172033",
        "muted": "#64748B",
        "border": "#DCE3ED",
        "accent": "#2563EB",
    }
    PLOTLY_TEMPLATE = "plotly_white"


# ==========================================================
# 3. CUSTOM CSS
# ==========================================================

st.markdown(
    f"""
    <style>

    /* Main application */

    .stApp {{
        background-color: var(--background-color);
        color: var(--text-color);
    }}

    .block-container {{
        max-width: 1500px;
        padding-top: 2rem;
        padding-bottom: 2rem;
    }}

    /* Hide Streamlit's automatic navigation */

    [data-testid="stSidebarNav"] {{
        display: none !important;
    }}

    /* Sidebar */

    [data-testid="stSidebar"] {{
        background-color: var(--secondary-background-color);
        border-right: 1px solid var(--border-color);
    }}

    [data-testid="stHeader"] {{
        background-color: var(--background-color);
    }}

    /* Branding */

    .brand-title {{
        font-size: 25px;
        font-weight: 800;
        color: {COLORS["accent"]};
        letter-spacing: -0.5px;
    }}

    .brand-subtitle {{
        font-size: 12px;
        color: var(--text-color);
        opacity: 0.65;
        margin-top: 5px;
    }}

    /* Main headings */

    .main-title {{
        font-size: 32px;
        font-weight: 750;
        color: var(--text-color);
        margin-bottom: 5px;
    }}

    .subtitle {{
        font-size: 14px;
        color: var(--text-color);
        opacity: 0.7;
        margin-bottom: 25px;
    }}

    .section-title {{
        font-size: 20px;
        font-weight: 700;
        color: var(--text-color);
        margin-top: 25px;
        margin-bottom: 14px;
    }}

    /* Metric cards */

    [data-testid="stMetric"] {{
        background-color: var(--secondary-background-color);
        border: 1px solid var(--border-color);
        border-radius: 12px;
        padding: 18px;
    }}

    /* Upload section */

    [data-testid="stFileUploader"] {{
        background-color: var(--secondary-background-color);
        border: 1px dashed {COLORS["accent"]};
        border-radius: 12px;
        padding: 15px;
    }}

    /* Tables */

    [data-testid="stDataFrame"] {{
        border: 1px solid var(--border-color);
        border-radius: 10px;
    }}

    /* Expanders */

    [data-testid="stExpander"] {{
        border: 1px solid var(--border-color);
        border-radius: 10px;
    }}

    /* Sidebar separators */

    [data-testid="stSidebar"] hr {{
        border-color: var(--border-color);
        margin-top: 20px;
        margin-bottom: 20px;
    }}

    /* Buttons */

    div.stButton > button {{
        border-radius: 8px;
        font-weight: 600;
    }}

    /* Footer */

    .footer {{
        text-align: center;
        color: var(--text-color);
        opacity: 0.6;
        font-size: 12px;
        padding: 15px;
    }}

    </style>
    """,
    unsafe_allow_html=True
)


# ==========================================================
# 4. SESSION STATE
# ==========================================================

if "dataframe" not in st.session_state:
    st.session_state["dataframe"] = None

if "dataset_name" not in st.session_state:
    st.session_state["dataset_name"] = None

if "loaded_file_signature" not in st.session_state:
    st.session_state["loaded_file_signature"] = None


# ==========================================================
# 5. SIDEBAR NAVIGATION
# ==========================================================

with st.sidebar:

    st.markdown(
        '<div class="brand-title">📊 DataPilot AI</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="brand-subtitle">'
        'Intelligent Data Analytics Platform'
        '</div>',
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown("### Navigation")

    st.page_link(
        "app.py",
        label="Dashboard",
        icon="🏠"
    )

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
    st.markdown("🟢 Plotly")

    st.divider()

    st.caption("AI Data Analyst")
    st.caption("Version 1.0")


# ==========================================================
# 6. DASHBOARD HEADER
# ==========================================================

st.markdown(
    '<div class="main-title">Analytics Dashboard</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Analyze datasets, monitor data quality, '
    'and discover insights using AI-powered analytics.'
    '</div>',
    unsafe_allow_html=True
)


# ==========================================================
# 7. DATASET UPLOAD
# ==========================================================

st.markdown(
    '<div class="section-title">📂 Dataset Management</div>',
    unsafe_allow_html=True
)

uploaded_file = st.file_uploader(
    "Upload your dataset",
    type=["csv", "xlsx"],
    help="Supported formats: CSV and Excel (.xlsx)"
)

if uploaded_file is not None:

    file_bytes = uploaded_file.getvalue()

    file_hash = hashlib.sha256(file_bytes).hexdigest()

    if st.session_state["loaded_file_signature"] != file_hash:

        try:

            with st.spinner("Processing your dataset..."):

                df_loaded = load_dataset(uploaded_file)

                load_dataframe(df_loaded)

                st.session_state["dataframe"] = df_loaded
                st.session_state["dataset_name"] = uploaded_file.name
                st.session_state["loaded_file_signature"] = file_hash

            st.success(
                f"Successfully loaded: {uploaded_file.name}"
            )

        except Exception as error:

            st.error(f"Dataset loading failed: {error}")


# ==========================================================
# 8. RETRIEVE DATASET
# ==========================================================

df = st.session_state["dataframe"]


# ==========================================================
# 9. DASHBOARD OVERVIEW
# ==========================================================

st.markdown(
    '<div class="section-title">📊 Dataset Overview</div>',
    unsafe_allow_html=True
)

if df is not None:

    total_rows = len(df)
    total_columns = len(df.columns)

    missing_values = int(df.isna().sum().sum())
    duplicate_rows = int(df.duplicated().sum())

    total_cells = total_rows * total_columns

    missing_percentage = (
        (missing_values / total_cells) * 100
        if total_cells > 0 else 0
    )

    completeness = 100 - missing_percentage

    # KPI CARDS

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Records", f"{total_rows:,}")
    col2.metric("Total Columns", f"{total_columns:,}")
    col3.metric("Missing Values", f"{missing_values:,}")
    col4.metric("Duplicate Rows", f"{duplicate_rows:,}")

    st.caption(
        f"Active Dataset: {st.session_state['dataset_name']}"
    )


    # ======================================================
    # 10. DATA QUALITY
    # ======================================================

    st.markdown(
        '<div class="section-title">🔍 Data Quality Overview</div>',
        unsafe_allow_html=True
    )

    quality_col1, quality_col2 = st.columns(2)

    with quality_col1:

        st.metric(
            "Missing Data",
            f"{missing_percentage:.2f}%"
        )

    with quality_col2:

        st.metric(
            "Data Completeness",
            f"{completeness:.2f}%"
        )

    st.progress(
        max(0.0, min(1.0, completeness / 100))
    )


    # ======================================================
    # 11. DATASET PREVIEW
    # ======================================================

    st.markdown(
        '<div class="section-title">📋 Dataset Preview</div>',
        unsafe_allow_html=True
    )

    st.caption("First 10 records")

    st.dataframe(
        df.head(10),
        use_container_width=True,
        hide_index=True
    )


    # ======================================================
    # 12. QUICK ANALYTICS
    # ======================================================

    st.markdown(
        '<div class="section-title">📈 Quick Analytics</div>',
        unsafe_allow_html=True
    )

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_columns = [
        col for col in df.columns
        if col not in numeric_columns
    ]

    if numeric_columns and categorical_columns:

        chart_col1, chart_col2 = st.columns(2)

        with chart_col1:

            category_column = st.selectbox(
                "Select Category",
                categorical_columns
            )

        with chart_col2:

            value_column = st.selectbox(
                "Select Numeric Value",
                numeric_columns
            )

        chart_data = (
            df.groupby(
                category_column,
                dropna=False
            )[value_column]
            .sum()
            .reset_index()
            .sort_values(
                value_column,
                ascending=False
            )
            .head(10)
        )

        fig = px.bar(
            chart_data,
            x=category_column,
            y=value_column,
            color=value_column,
            title=f"{value_column} by {category_column}",
            template=PLOTLY_TEMPLATE,
            color_continuous_scale="Blues"
        )

        fig.update_layout(
            margin=dict(l=20, r=20, t=60, b=20),
            font=dict(color=COLORS["text"])
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    elif numeric_columns:

        selected_column = st.selectbox(
            "Select Numeric Column",
            numeric_columns
        )

        fig = px.histogram(
            df,
            x=selected_column,
            title=f"Distribution of {selected_column}",
            template=PLOTLY_TEMPLATE,
            color_discrete_sequence=[COLORS["accent"]]
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:

        st.info(
            "No numeric columns available for quick analytics."
        )


    # ======================================================
    # 13. COLUMN INFORMATION
    # ======================================================

    st.markdown(
        '<div class="section-title">🧾 Column Information</div>',
        unsafe_allow_html=True
    )

    with st.expander("View detailed column information"):

        column_info = pd.DataFrame({
            "Column": df.columns,
            "Data Type": df.dtypes.astype(str).values,
            "Missing Values": df.isna().sum().values,
            "Unique Values": df.nunique().values
        })

        st.dataframe(
            column_info,
            use_container_width=True,
            hide_index=True
        )


    # ======================================================
    # 14. DATASET SUMMARY
    # ======================================================

    st.markdown(
        '<div class="section-title">📌 Dataset Summary</div>',
        unsafe_allow_html=True
    )

    summary_col1, summary_col2 = st.columns(2)

    with summary_col1:

        st.markdown("**Numeric Columns**")

        if numeric_columns:
            st.write(", ".join(numeric_columns))
        else:
            st.caption("No numeric columns found.")

    with summary_col2:

        st.markdown("**Categorical Columns**")

        if categorical_columns:
            st.write(", ".join(categorical_columns))
        else:
            st.caption("No categorical columns found.")


else:

    # ======================================================
    # 15. EMPTY DASHBOARD
    # ======================================================

    st.info(
        "Welcome to DataPilot AI! "
        "Upload a CSV or Excel dataset to begin your analysis."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Records", "—")
    col2.metric("Total Columns", "—")
    col3.metric("Missing Values", "—")

    st.markdown(
        '<div class="section-title">✨ Platform Capabilities</div>',
        unsafe_allow_html=True
    )

    feature1, feature2, feature3 = st.columns(3)

    with feature1:

        st.markdown("### 📊 Data Analysis")
        st.caption(
            "Explore datasets, statistics and data quality."
        )

    with feature2:

        st.markdown("### 🤖 AI Analyst")
        st.caption(
            "Ask questions about your data using natural language."
        )

    with feature3:

        st.markdown("### 📈 Visualization")
        st.caption(
            "Create interactive charts and discover patterns."
        )


# ==========================================================
# 16. FOOTER
# ==========================================================

st.divider()

st.markdown(
    '<div class="footer">'
    'DataPilot AI | Powered by Groq, DuckDB, Pandas and Plotly'
    '</div>',
    unsafe_allow_html=True
)
