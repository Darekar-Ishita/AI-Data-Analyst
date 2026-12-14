
import io
import re

import pandas as pd
import plotly.express as px
import plotly.figure_factory as ff
import streamlit as st

from src.dashboard_image import create_dashboard_png
from src.ui import apply_global_styles, render_sidebar


# ==========================================================
# 1. PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="Visualizations | DataPilot AI",
    page_icon="assets/datapilot-icon.png",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_global_styles()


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

[data-testid="stSidebarNav"] {
    display: none !important;
}

.block-container {
    max-width: 1500px;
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

render_sidebar()


# ==========================================================
# 5. PAGE HEADER
# ==========================================================

st.markdown(
    '<div class="page-title">📈 Visualizations</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="page-subtitle">'
    'Transform your dataset into interactive charts and discover patterns.'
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
        "Upload a CSV or Excel file from the Dashboard first."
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

numeric_columns = df.select_dtypes(
    include="number"
).columns.tolist()

categorical_columns = [
    column for column in df.columns
    if column not in numeric_columns
]


# ==========================================================
# 7. DATASET SUMMARY
# ==========================================================

st.markdown(
    '<div class="section-title">Dataset Summary</div>',
    unsafe_allow_html=True
)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Dataset", dataset_name)
col2.metric("Total Records", f"{len(df):,}")
col3.metric("Total Columns", f"{len(df.columns):,}")
col4.metric("Numeric Columns", f"{len(numeric_columns):,}")

st.markdown(
    '<div class="section-title">Download Complete Dashboard</div>',
    unsafe_allow_html=True
)
st.caption(
    "Export a single PNG with dataset metrics, category performance, "
    "numeric distribution, correlation, and trends when available."
)

image_state_key = "visualization_dashboard_png"
signature_state_key = "visualization_dashboard_signature"
dataset_signature = st.session_state.get("loaded_file_signature")
if not dataset_signature:
    dataset_signature = (
        f"{dataset_name}:{len(df)}:{','.join(map(str, df.columns))}"
    )
dataset_signature = f"{dataset_signature}:{dataset_name}"

if st.session_state.get(signature_state_key) != dataset_signature:
    st.session_state.pop(image_state_key, None)
    st.session_state[signature_state_key] = dataset_signature

if image_state_key not in st.session_state:
    with st.spinner("Preparing your dashboard image..."):
        st.session_state[image_state_key] = create_dashboard_png(
            df,
            dataset_name,
        )

safe_dataset_name = re.sub(
    r"[^A-Za-z0-9_-]+",
    "_",
    dataset_name.rsplit(".", 1)[0],
).strip("_") or "dataset"
st.download_button(
    "Download Complete Dashboard (PNG)",
    data=st.session_state[image_state_key],
    file_name=f"{safe_dataset_name}_dashboard.png",
    mime="image/png",
    key="download_complete_dashboard_png",
)

st.divider()


# ==========================================================
# 8. CHART RECOMMENDATIONS
# ==========================================================

st.markdown(
    '<div class="section-title">Recommended Charts</div>',
    unsafe_allow_html=True
)

recommendations = []

if categorical_columns and numeric_columns:
    recommendations.extend([
        "Bar Chart",
        "Pie Chart"
    ])

if len(numeric_columns) >= 2:
    recommendations.extend([
        "Scatter Plot",
        "Correlation Heatmap"
    ])

if numeric_columns:
    recommendations.append("Histogram")

if df.shape[0] > 1 and len(df.columns) >= 2:
    recommendations.append("Line Chart")

if not recommendations:
    recommendations.append("No recommended chart available")

recommendation_cols = st.columns(min(3, len(recommendations)))

for index, recommendation in enumerate(recommendations):

    with recommendation_cols[index % len(recommendation_cols)]:

        st.info(f"📊 {recommendation}")


# ==========================================================
# 9. CHART BUILDER
# ==========================================================

st.divider()

st.markdown(
    '<div class="section-title">Interactive Chart Builder</div>',
    unsafe_allow_html=True
)

chart_types = [
    "Bar Chart",
    "Line Chart",
    "Pie Chart",
    "Scatter Plot",
    "Histogram",
    "Correlation Heatmap"
]

chart_type = st.selectbox(
    "Select chart type",
    chart_types
)


# ----------------------------------------------------------
# Chart controls
# ----------------------------------------------------------

if chart_type == "Correlation Heatmap":

    if len(numeric_columns) < 2:

        st.warning(
            "A correlation heatmap requires at least two numeric columns."
        )
        st.stop()

    selected_numeric = st.multiselect(
        "Select numeric columns",
        numeric_columns,
        default=numeric_columns[:min(8, len(numeric_columns))]
    )

    if len(selected_numeric) < 2:

        st.warning("Select at least two numeric columns.")
        st.stop()

else:

    if not df.columns.tolist():

        st.warning("No columns are available.")
        st.stop()

    control_col1, control_col2 = st.columns(2)

    with control_col1:

        if chart_type in ["Bar Chart", "Line Chart"]:

            x_column = st.selectbox(
                "X-axis column",
                df.columns.tolist(),
                key="chart_x"
            )

        elif chart_type == "Pie Chart":

            if not categorical_columns:

                st.warning(
                    "Pie charts require a categorical column."
                )
                st.stop()

            x_column = st.selectbox(
                "Category column",
                categorical_columns,
                key="pie_x"
            )

        elif chart_type == "Scatter Plot":

            if len(numeric_columns) < 2:

                st.warning(
                    "Scatter plots require at least two numeric columns."
                )
                st.stop()

            x_column = st.selectbox(
                "X-axis numeric column",
                numeric_columns,
                key="scatter_x"
            )

        elif chart_type == "Histogram":

            if not numeric_columns:

                st.warning(
                    "Histograms require a numeric column."
                )
                st.stop()

            x_column = st.selectbox(
                "Numeric column",
                numeric_columns,
                key="hist_x"
            )

    with control_col2:

        if chart_type in ["Bar Chart", "Line Chart"]:

            if not numeric_columns:

                st.warning(
                    "This chart requires a numeric Y-axis column."
                )
                st.stop()

            y_column = st.selectbox(
                "Y-axis numeric column",
                numeric_columns,
                key="chart_y"
            )

        elif chart_type == "Pie Chart":

            y_column = st.selectbox(
                "Values column (optional)",
                ["Count of records"] + numeric_columns,
                key="pie_y"
            )

        elif chart_type == "Scatter Plot":

            available_y = [
                column for column in numeric_columns
                if column != x_column
            ]

            if not available_y:

                st.warning("Choose two different numeric columns.")
                st.stop()

            y_column = st.selectbox(
                "Y-axis numeric column",
                available_y,
                key="scatter_y"
            )

        elif chart_type == "Histogram":

            number_of_bins = st.slider(
                "Number of bins",
                min_value=5,
                max_value=100,
                value=20
            )


# ==========================================================
# 10. OPTIONAL CATEGORY FILTER
# ==========================================================

filtered_df = df.copy()

if categorical_columns:

    with st.expander("Optional: Filter chart data"):

        filter_column = st.selectbox(
            "Filter by category",
            ["No filter"] + categorical_columns,
            key="visual_filter_column"
        )

        if filter_column != "No filter":

            available_values = (
                filtered_df[filter_column]
                .dropna()
                .astype(str)
                .unique()
                .tolist()
            )

            selected_filter_values = st.multiselect(
                "Select values",
                sorted(available_values),
                key="visual_filter_values"
            )

            if selected_filter_values:

                filtered_df = filtered_df[
                    filtered_df[filter_column]
                    .astype(str)
                    .isin(selected_filter_values)
                ]


# ==========================================================
# 11. GENERATE CHART
# ==========================================================

st.markdown(
    '<div class="section-title">Chart Output</div>',
    unsafe_allow_html=True
)

try:

    fig = None

    if chart_type == "Bar Chart":

        chart_df = filtered_df[[x_column, y_column]].dropna()

        if chart_df.empty:
            st.warning("No valid data available for this chart.")
            st.stop()

        fig = px.bar(
            chart_df,
            x=x_column,
            y=y_column,
            title=f"{y_column} by {x_column}",
            template=PLOTLY_TEMPLATE,
            color=x_column
        )

    elif chart_type == "Line Chart":

        chart_df = filtered_df[[x_column, y_column]].dropna()

        if chart_df.empty:
            st.warning("No valid data available for this chart.")
            st.stop()

        fig = px.line(
            chart_df,
            x=x_column,
            y=y_column,
            title=f"{y_column} over {x_column}",
            template=PLOTLY_TEMPLATE,
            markers=True
        )

    elif chart_type == "Pie Chart":

        if y_column == "Count of records":

            chart_df = (
                filtered_df[x_column]
                .value_counts()
                .reset_index()
            )

            chart_df.columns = [x_column, "Record Count"]

            value_column = "Record Count"

        else:

            chart_df = (
                filtered_df.groupby(
                    x_column,
                    dropna=False
                )[y_column]
                .sum()
                .reset_index()
            )

            value_column = y_column

        chart_df = chart_df.dropna(subset=[x_column])

        if chart_df.empty:
            st.warning("No valid data available for this chart.")
            st.stop()

        fig = px.pie(
            chart_df,
            names=x_column,
            values=value_column,
            title=f"{value_column} by {x_column}",
            template=PLOTLY_TEMPLATE,
            hole=0.35
        )

    elif chart_type == "Scatter Plot":

        chart_df = filtered_df[[x_column, y_column]].dropna()

        if chart_df.empty:
            st.warning("No valid data available for this chart.")
            st.stop()

        fig = px.scatter(
            chart_df,
            x=x_column,
            y=y_column,
            title=f"{y_column} vs {x_column}",
            template=PLOTLY_TEMPLATE,
            trendline=None
        )

    elif chart_type == "Histogram":

        chart_df = filtered_df[[x_column]].dropna()

        if chart_df.empty:
            st.warning("No valid data available for this chart.")
            st.stop()

        fig = px.histogram(
            chart_df,
            x=x_column,
            nbins=number_of_bins,
            title=f"Distribution of {x_column}",
            template=PLOTLY_TEMPLATE
        )

    elif chart_type == "Correlation Heatmap":

        chart_df = filtered_df[selected_numeric].dropna()

        if chart_df.empty:
            st.warning("No valid data available for this chart.")
            st.stop()

        correlation_matrix = chart_df.corr()

        fig = px.imshow(
            correlation_matrix,
            text_auto=".2f",
            color_continuous_scale="RdBu_r",
            zmin=-1,
            zmax=1,
            title="Correlation Heatmap",
            template=PLOTLY_TEMPLATE
        )

    if fig is not None:

        fig.update_layout(
            height=550,
            margin=dict(l=30, r=30, t=70, b=30)
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

        # Download chart as interactive HTML.
        html_data = fig.to_html(
            full_html=True,
            include_plotlyjs="cdn"
        )

        st.download_button(
            "⬇ Download Interactive Chart (HTML)",
            data=html_data,
            file_name="datapilot_visualization.html",
            mime="text/html"
        )

except Exception as error:

    st.error("Unable to generate the selected chart.")

    with st.expander("Technical error details"):
        st.code(str(error))


# ==========================================================
# 12. DOWNLOAD FILTERED DATA
# ==========================================================

st.divider()

st.markdown(
    '<div class="section-title">Export Chart Data</div>',
    unsafe_allow_html=True
)

csv_data = filtered_df.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    "⬇ Download Filtered Dataset (CSV)",
    data=csv_data,
    file_name="visualization_data.csv",
    mime="text/csv"
)


# ==========================================================
# 13. FOOTER
# ==========================================================

st.divider()

st.caption(
    "DataPilot AI | Interactive Visualizations | Powered by Plotly"
)
