
import hashlib
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.data_loader import load_dataset
from src.database import load_dataframe
from src.dataset_operations import append_dataframes, join_dataframes
from src.ui import apply_global_styles, render_sidebar


# ==========================================================
# 1. PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="DataPilot AI | Analytics Dashboard",
    page_icon="assets/datapilot-icon.png",
    layout="wide",
    initial_sidebar_state="expanded"
)


def _unique_dataset_name(base_name, datasets):
    path = Path(base_name)
    candidate = path.name
    suffix = 2

    while candidate in datasets:
        candidate = f"{path.stem} ({suffix}){path.suffix}"
        suffix += 1

    return candidate


def _activate_dataset(dataset_name, sync_selector=False):
    dataframe = st.session_state["datasets"][dataset_name]
    st.session_state["active_dataset_name"] = dataset_name
    st.session_state["dataframe"] = dataframe
    st.session_state["dataset_name"] = dataset_name
    load_dataframe(dataframe)

    if sync_selector:
        st.session_state["active_dataset_selector"] = dataset_name


apply_global_styles()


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

if "datasets" not in st.session_state:
    st.session_state["datasets"] = {}

if "active_dataset_name" not in st.session_state:
    st.session_state["active_dataset_name"] = None

if "uploaded_file_signatures" not in st.session_state:
    st.session_state["uploaded_file_signatures"] = set()

if not st.session_state["datasets"] and st.session_state["dataframe"] is not None:
    existing_name = st.session_state["dataset_name"] or "Uploaded dataset"
    st.session_state["datasets"][existing_name] = st.session_state["dataframe"]
    st.session_state["active_dataset_name"] = existing_name

if (
    st.session_state["datasets"]
    and st.session_state["active_dataset_name"] not in st.session_state["datasets"]
):
    _activate_dataset(next(iter(st.session_state["datasets"])), sync_selector=True)


# ==========================================================
# 5. SIDEBAR NAVIGATION
# ==========================================================

render_sidebar()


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

uploaded_files = st.file_uploader(
    "Upload your dataset",
    type=["csv", "xlsx"],
    help="Upload one or more CSV or Excel files (.xlsx).",
    accept_multiple_files=True,
)

if uploaded_files:
    newly_loaded_names = []
    for uploaded_file in uploaded_files:
        file_hash = hashlib.sha256(uploaded_file.getvalue()).hexdigest()
        if file_hash in st.session_state["uploaded_file_signatures"]:
            continue
        try:
            with st.spinner("Processing your dataset..."):
                df_loaded = load_dataset(uploaded_file)
            dataset_name = _unique_dataset_name(
                uploaded_file.name,
                st.session_state["datasets"],
            )
            st.session_state["datasets"][dataset_name] = df_loaded
            st.session_state["uploaded_file_signatures"].add(file_hash)
            newly_loaded_names.append(dataset_name)
            st.success(f"Loaded dataset: {dataset_name}")
        except Exception as error:
            st.error(f"Could not load {uploaded_file.name}: {error}")

    if newly_loaded_names:
        _activate_dataset(newly_loaded_names[-1], sync_selector=True)


dataset_names = list(st.session_state["datasets"])
if len(dataset_names) >= 2:
    st.caption(
        f"{len(dataset_names)} datasets are available. Choose datasets below "
        "to keep them separate, append matching files, or join related files."
    )

    combine_mode = st.radio(
        "Combine datasets",
        options=[
            "Join related files by a key",
            "Append files with matching columns",
        ],
        horizontal=True,
    )

    if combine_mode == "Append files with matching columns":
        append_names = st.multiselect(
            "Choose datasets to append",
            options=dataset_names,
            default=dataset_names[:2],
            key="append_dataset_names",
        )

        if len(append_names) < 2:
            st.info("Select at least two datasets to append.")
        else:
            expected_columns = set(
                st.session_state["datasets"][append_names[0]].columns
            )
            columns_match = all(
                set(st.session_state["datasets"][name].columns)
                == expected_columns
                for name in append_names[1:]
            )

            if not columns_match:
                st.warning(
                    "The selected datasets must have the same column names "
                    "to append rows."
                )
            else:
                append_signature = tuple(append_names)
                if st.button("Preview appended dataset", key="preview_append"):
                    try:
                        st.session_state["append_preview"] = append_dataframes(
                            [
                                st.session_state["datasets"][name]
                                for name in append_names
                            ]
                        )
                        st.session_state["append_preview_signature"] = (
                            append_signature
                        )
                    except ValueError as error:
                        st.error(f"Could not append datasets: {error}")

                if (
                    st.session_state.get("append_preview_signature")
                    == append_signature
                ):
                    append_preview = st.session_state["append_preview"]
                    st.caption(
                        f"Preview: {len(append_preview):,} rows and "
                        f"{len(append_preview.columns):,} columns."
                    )
                    st.dataframe(
                        append_preview.head(10),
                        width="stretch",
                        hide_index=True,
                    )
                    if st.button("Add appended dataset", key="add_appended"):
                        combined_name = _unique_dataset_name(
                            f"Appended: {' + '.join(append_names)}",
                            st.session_state["datasets"],
                        )
                        st.session_state["datasets"][combined_name] = (
                            append_preview
                        )
                        _activate_dataset(combined_name, sync_selector=True)
                        st.session_state["append_preview_signature"] = None
                        st.session_state["append_preview"] = None
                        st.success(f"Added and selected {combined_name}.")

    else:
        left_name = st.selectbox(
            "Left dataset",
            options=dataset_names,
            key="join_left_dataset",
        )
        right_options = [name for name in dataset_names if name != left_name]
        right_name = st.selectbox(
            "Right dataset",
            options=right_options,
            key="join_right_dataset",
        )

        left_dataframe = st.session_state["datasets"][left_name]
        right_dataframe = st.session_state["datasets"][right_name]
        left_columns = list(left_dataframe.columns)
        right_columns = list(right_dataframe.columns)

        left_key = st.selectbox("Left join column", options=left_columns)
        right_key_default = (
            right_columns.index(left_key)
            if left_key in right_columns
            else 0
        )
        right_key = st.selectbox(
            "Right join column",
            options=right_columns,
            index=right_key_default,
        )
        join_type_labels = {
            "Left (keep every left row)": "left",
            "Inner (keep matching rows)": "inner",
            "Right (keep every right row)": "right",
            "Full (keep all rows)": "outer",
        }
        join_type_label = st.selectbox(
            "Join type",
            options=list(join_type_labels),
        )
        join_type = join_type_labels[join_type_label]
        join_signature = (
            left_name,
            left_key,
            right_name,
            right_key,
            join_type,
        )

        if (
            left_dataframe[left_key].duplicated().any()
            and right_dataframe[right_key].duplicated().any()
        ):
            st.warning(
                "Both join columns contain duplicates. This can create "
                "many-to-many matches and increase the result size."
            )

        st.caption(
            "Joining creates a new dataset and keeps both original datasets."
        )
        if st.button("Preview joined dataset", key="preview_join"):
            try:
                st.session_state["join_preview"] = join_dataframes(
                    left_dataframe,
                    right_dataframe,
                    left_key,
                    right_key,
                    join_type,
                )
                st.session_state["join_preview_signature"] = join_signature
            except (TypeError, ValueError) as error:
                st.error(f"Could not join datasets: {error}")

        if st.session_state.get("join_preview_signature") == join_signature:
            join_preview = st.session_state["join_preview"]
            st.caption(
                f"Preview: {len(join_preview):,} rows and "
                f"{len(join_preview.columns):,} columns."
            )
            st.dataframe(
                join_preview.head(10),
                width="stretch",
                hide_index=True,
            )
            if join_preview.empty:
                st.warning(
                    "This join has no matching rows. Choose another join type "
                    "or key before adding it."
                )
            elif st.button("Add joined dataset", key="add_joined"):
                joined_name = _unique_dataset_name(
                    f"Joined: {left_name} + {right_name}",
                    st.session_state["datasets"],
                )
                st.session_state["datasets"][joined_name] = join_preview
                _activate_dataset(joined_name, sync_selector=True)
                st.session_state["join_preview_signature"] = None
                st.session_state["join_preview"] = None
                st.success(f"Added and selected {joined_name}.")


dataset_names = list(st.session_state["datasets"])
if dataset_names:
    active_dataset_name = st.session_state["active_dataset_name"]
    active_index = (
        dataset_names.index(active_dataset_name)
        if active_dataset_name in dataset_names
        else 0
    )
    selected_dataset_name = st.selectbox(
        "Active dataset",
        options=dataset_names,
        index=active_index,
        key="active_dataset_selector",
        help="Choose which dataset the analysis pages use.",
    )
    if selected_dataset_name != st.session_state["active_dataset_name"]:
        _activate_dataset(selected_dataset_name)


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
        width="stretch",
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
            width="stretch"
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
            width="stretch"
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
            width="stretch",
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
