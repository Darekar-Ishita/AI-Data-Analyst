
import streamlit as st


def apply_global_styles():

    st.markdown("""
    <style>

    /* Hide Streamlit's duplicate automatic navigation */
    [data-testid="stSidebarNav"] {
        display: none !important;
    }

    #root,
    #root > div,
    [data-testid="stApp"],
    [data-testid="stAppViewContainer"] {
        background-color: inherit !important;
    }

    /* Consistent sidebar */
    [data-testid="stSidebar"] {
        background-color: inherit !important;
        border-right: 1px solid rgba(128, 128, 128, 0.25);
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1.5rem;
    }

    [data-testid="stSidebar"] hr {
        border-color: rgba(128, 128, 128, 0.25);
        margin-top: 20px;
        margin-bottom: 20px;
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

    @media (max-width: 768px) {
        .stApp .block-container {
            padding-top: 1.25rem;
            padding-bottom: 2rem;
        }

        .stApp .page-heading,
        .stApp .page-title,
        .stApp .main-title {
            font-size: 24px;
            line-height: 1.25;
        }

        .stApp [data-testid="stMetric"] {
            padding: 12px;
        }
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

        st.page_link(
            "pages/5_What_if_Analysis.py",
            label="What-if Analysis",
            icon="🧪"
        )

        st.divider()

        st.caption("DataPilot AI | Version 1.0")
