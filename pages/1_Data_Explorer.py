
import io

import pandas as pd
import plotly.express as px
import streamlit as st


# ==========================================================
# 1. PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="Data Explorer | DataPilot AI",
    page_icon="📁",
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

if current_theme not in ("light", "dark"):
    current_theme = "dark"

PLOTLY_TEMPLATE = (
    "plotly_dark" if current_theme == "dark"
    else "plotly_white"
)


# ==========================================================
# 3. CUSTOM CSS
# ==========================================================

st.markdown("""
<style>

/* Hide Streamlit's automatically generated page navigation */
[data-testid="stSidebarNav"] {
    display: none !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    min-width: 260px;
}

/* Main page */
.block-container {
    max-width: 1500px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* Page headings */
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

/* Metric cards */
[data-testid="stMetric"] {
    background-color: var(--secondary-background-color);
    border: 1px solid var(--border-color);
    border-radius: 12px;
    padding: 16px;
}

/* Expanders */
[data-testid="stExpander"] {
    border: 1px solid var(--border-color);
    border-radius: 10px;
}

/* Sidebar title */
.sidebar-title {
    font-size: 24px;
    font-weight: 750;
}

</style>
""", unsafe_allow_html=True)


# ==========================================================
# 4. CUSTOM SIDEBAR
# ==========================================================

with st.sidebar:

    st.markdown(
        '<div class="sidebar-title">📊 DataPilot AI</div>',
        unsafe_allow_html=True
    )

    st.caption("Intelligent Data Analytics Platform")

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

    st.caption("DataPilot AI | Version 1.0")


# ==========================================================
# 5. PAGE HEADER
# ==========================================================

st.markdown(
    '<div class="page-title">📁 Data Explorer</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="page-subtitle">'
    'Explore, inspect, filter and understand your dataset.'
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
        "Please return to the Dashboard and upload a CSV or Excel file."
    )

    st.page_link(
        "app.py",
        label="Go to Dashboard",
        icon="🏠"
    )

    st.stop()


# Always work on a copy.
original_df = df.copy()

total_rows = len(original_df)
total_columns = len(original_df.columns)

dataset_name = st.session_state.get(
    "dataset_name",
    "Uploaded dataset"
)


# ==========================================================
# 7. DATASET OVERVIEW
# ==========================================================

missing_values = int(original_df.isna().sum().sum())
duplicate_rows = int(original_df.duplicated().sum())

st.markdown(
    '<div class="section-title">Dataset Overview</div>',
    unsafe_allow_html=True
)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Records", f"{total_rows:,}")
col2.metric("Total Columns", f"{total_columns:,}")
col3.metric("Missing Values", f"{missing_values:,}")
col4.metric("Duplicate Rows", f"{duplicate_rows:,}")

st.caption(f"Dataset: {dataset_name}")


# ==========================================================
# 8. DATASET PREVIEW
# ==========================================================

st.markdown(
    '<div class="section-title">Dataset Preview</div>',
    unsafe_allow_html=True
)

rows_per_page = st.selectbox(
    "Rows to display",
    [10, 25, 50, 100, 250],
    index=1
)

st.dataframe(
    original_df.head(rows_per_page),
    use_container_width=True,
    hide_index=True
)


# ==========================================================
# 9. FILTER DATASET
# ==========================================================

st.markdown(
    '<div class="section-title">Filter Dataset</div>',
    unsafe_allow_html=True
)

filtered_df = original_df.copy()

filter_column = st.selectbox(
    "Select column to filter",
    ["None"] + original_df.columns.tolist()
)

if filter_column != "None":

    selected_series = original_df[filter_column]

    if pd.api.types.is_numeric_dtype(selected_series):

        valid_values = selected_series.dropna()

        if not valid_values.empty:

            min_value = float(valid_values.min())
            max_value = float(valid_values.max())

            if min_value < max_value:

                selected_range = st.slider(
                    "Select numeric range",
                    min_value=min_value,
                    max_value=max_value,
                    value=(min_value, max_value)
                )

                filtered_df = filtered_df[
                    selected_series.between(
                        selected_range[0],
                        selected_range[1]
                    )
                ]

            else:
                st.info(
                    "This column contains only one distinct numeric value."
                )

    elif pd.api.types.is_datetime64_any_dtype(selected_series):

        valid_dates = selected_series.dropna()

        if not valid_dates.empty:

            date_range = st.date_input(
                "Select date range",
                value=(
                    valid_dates.min().date(),
                    valid_dates.max().date()
                )
            )

            if isinstance(date_range, (tuple, list)) and len(date_range) == 2:

                start_date, end_date = date_range

                filtered_df = filtered_df[
                    selected_series.dt.date.between(
                        start_date,
                        end_date
                    )
                ]

    else:

        unique_values = (
            selected_series.dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        search_value = st.text_input(
            "Search in selected column",
            placeholder="Enter a value..."
        )

        if search_value:

            filtered_df = filtered_df[
                selected_series.astype(str).str.contains(
                    search_value,
                    case=False,
                    na=False,
                    regex=False
                )
            ]

        if unique_values:

            selected_values = st.multiselect(
                "Select specific values (optional)",
                options=sorted(unique_values),
                max_selections=100
            )

            if selected_values:

                filtered_df = filtered_df[
                    selected_series.astype(str).isin(
                        selected_values
                    )
                ]


# ==========================================================
# 10. FILTERED RESULTS
# ==========================================================

st.markdown(
    '<div class="section-title">Filtered Results</div>',
    unsafe_allow_html=True
)

st.metric(
    "Matching Records",
    f"{len(filtered_df):,}"
)

st.dataframe(
    filtered_df,
    use_container_width=True,
    hide_index=True
)


# ==========================================================
# 11. COLUMN INFORMATION
# ==========================================================

st.markdown(
    '<div class="section-title">Column Information</div>',
    unsafe_allow_html=True
)

column_info = pd.DataFrame({
    "Column": original_df.columns,
    "Data Type": original_df.dtypes.astype(str).values,
    "Missing Values": original_df.isna().sum().values,
    "Unique Values": original_df.nunique().values,
    "Missing Percentage": (
        original_df.isna().mean().values * 100
    ).round(2)
})

st.dataframe(
    column_info,
    use_container_width=True,
    hide_index=True
)


# ==========================================================
# 12. STATISTICAL ANALYSIS
# ==========================================================

st.markdown(
    '<div class="section-title">Statistical Analysis</div>',
    unsafe_allow_html=True
)

numeric_df = original_df.select_dtypes(include="number")

if not numeric_df.empty:

    st.dataframe(
        numeric_df.describe().T,
        use_container_width=True
    )

else:

    st.info(
        "No numeric columns are available for statistical analysis."
    )


# ==========================================================
# 13. MISSING VALUE ANALYSIS
# ==========================================================

st.markdown(
    '<div class="section-title">Missing Value Analysis</div>',
    unsafe_allow_html=True
)

missing_data = pd.DataFrame({
    "Column": original_df.columns,
    "Missing Values": original_df.isna().sum().values
})

missing_data = missing_data[
    missing_data["Missing Values"] > 0
]

if not missing_data.empty:

    fig = px.bar(
        missing_data,
        x="Column",
        y="Missing Values",
        title="Missing Values by Column",
        template=PLOTLY_TEMPLATE,
        color="Missing Values",
        color_continuous_scale="Blues"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

else:

    st.success("No missing values found in this dataset.")


# ==========================================================
# 14. DUPLICATE RECORDS
# ==========================================================

st.markdown(
    '<div class="section-title">Duplicate Records</div>',
    unsafe_allow_html=True
)

if duplicate_rows > 0:

    st.warning(
        f"{duplicate_rows} duplicate records were detected."
    )

    if st.checkbox("Show duplicate records"):

        duplicates = original_df[
            original_df.duplicated(keep=False)
        ]

        st.dataframe(
            duplicates,
            use_container_width=True,
            hide_index=True
        )

else:

    st.success("No duplicate records found.")


# ==========================================================
# 15. DOWNLOAD DATA
# ==========================================================

st.markdown(
    '<div class="section-title">Export Dataset</div>',
    unsafe_allow_html=True
)

download_col1, download_col2 = st.columns(2)

csv_data = filtered_df.to_csv(
    index=False
).encode("utf-8")

with download_col1:

    st.download_button(
        "⬇ Download Filtered CSV",
        data=csv_data,
        file_name="filtered_dataset.csv",
        mime="text/csv",
        use_container_width=True
    )


with download_col2:

    excel_buffer = io.BytesIO()

    with pd.ExcelWriter(
        excel_buffer,
        engine="openpyxl"
    ) as writer:

        filtered_df.to_excel(
            writer,
            index=False,
            sheet_name="Filtered Data"
        )

    st.download_button(
        "⬇ Download Filtered Excel",
        data=excel_buffer.getvalue(),
        file_name="filtered_dataset.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True
    )


# ==========================================================
# 16. FOOTER
# ==========================================================

st.divider()

st.caption(
    "DataPilot AI | Data Explorer | Powered by Pandas and Streamlit"
)
