
import streamlit as st


def apply_global_styles():

    st.markdown("""
    <style>

    /* Hide Streamlit's duplicate automatic navigation */
    [data-testid="stSidebarNav"] {
        display: none !important;
    }

    /* Consistent sidebar */
    [data-testid="stSidebar"] {
        min-width: 270px;
        max-width: 270px;
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1.5rem;
    }

    /* Consistent main content */
    .block-container {
        max-width: 1450px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    /* Brand */
    .datapilot-brand {
        font-size: 27px;
        font-weight: 800;
        letter-spacing: -0.7px;
        color: var(--text-color);
        margin-bottom: 4px;
    }

    .datapilot-subtitle {
        font-size: 14px;
        color: var(--text-color);
        opacity: 0.65;
        margin-bottom: 22px;
    }

    /* Page headings */
    .page-heading {
        font-size: 32px;
        font-weight: 800;
        color: var(--text-color);
        margin-bottom: 5px;
    }

    .page-description {
        font-size: 16px;
        color: var(--text-color);
        opacity: 0.7;
        margin-bottom: 28px;
    }

    /* Metrics */
    [data-testid="stMetric"] {
        background: var(--secondary-background-color);
        border: 1px solid var(--border-color);
        border-radius: 12px;
        padding: 16px;
    }

    /* Consistent buttons */
    .stButton button,
    .stDownloadButton button {
        border-radius: 8px;
    }

    /* Consistent tables */
    [data-testid="stDataFrame"] {
        border-radius: 10px;
        overflow: hidden;
    }

    </style>
    """, unsafe_allow_html=True)


def render_sidebar():

    with st.sidebar:

        st.markdown(
            '<div class="datapilot-brand">📊 DataPilot AI</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="datapilot-subtitle">'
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

        st.caption("DataPilot AI | Version 1.0")
