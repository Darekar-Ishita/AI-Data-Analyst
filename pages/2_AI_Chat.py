
import streamlit as st
import pandas as pd

from src.ai_engine import generate_sql, generate_insights
from src.database import get_schema, execute_query
from src.sql_validator import validate_sql


# ==========================================================
# 1. PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="AI Analyst Chat | DataPilot AI",
    page_icon="🤖",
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
    max-width: 1200px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* Chat messages */
[data-testid="stChatMessage"] {
    border: 1px solid var(--border-color);
    border-radius: 12px;
    padding: 12px;
}

/* Expanders */
[data-testid="stExpander"] {
    border: 1px solid var(--border-color);
    border-radius: 10px;
}

/* Page heading */
.page-title {
    font-size: 32px;
    font-weight: 750;
    margin-bottom: 5px;
}

.page-subtitle {
    opacity: 0.7;
    margin-bottom: 25px;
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
    st.markdown("🟢 SQL Validator")

    st.divider()

    st.caption("DataPilot AI | Version 1.0")


# ==========================================================
# 5. PAGE HEADER
# ==========================================================

st.markdown(
    '<div class="page-title">🤖 AI Analyst Chat</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="page-subtitle">'
    'Ask questions about your dataset using natural language. '
    'Get SQL-powered answers and AI-generated insights.'
    '</div>',
    unsafe_allow_html=True
)


# ==========================================================
# 6. CHECK DATASET
# ==========================================================

df = st.session_state.get("dataframe")

if df is None or not isinstance(df, pd.DataFrame):

    st.warning("No dataset has been uploaded yet.")

    st.info(
        "Go to the Dashboard and upload a CSV or Excel dataset first."
    )

    st.page_link(
        "app.py",
        label="Go to Dashboard",
        icon="🏠"
    )

    st.stop()


# ==========================================================
# 7. DATASET INFORMATION
# ==========================================================

dataset_name = st.session_state.get(
    "dataset_name",
    "Uploaded dataset"
)

col1, col2, col3 = st.columns(3)

col1.metric("Dataset", dataset_name)
col2.metric("Total Records", f"{len(df):,}")
col3.metric("Total Columns", f"{len(df.columns):,}")

st.divider()


# ==========================================================
# 8. EXAMPLE QUESTIONS
# ==========================================================

st.markdown("### 💡 Try asking questions like these")

example_questions = [
    "What is the total sales?",
    "Which product generated the highest profit?",
    "Compare sales across regions.",
    "Show the top 5 products by sales.",
]

for question in example_questions:
    st.markdown(f"- {question}")


st.divider()


# ==========================================================
# 9. CHAT SESSION
# ==========================================================

if "ai_chat_messages" not in st.session_state:

    st.session_state["ai_chat_messages"] = []


# ==========================================================
# 10. DISPLAY CHAT HISTORY
# ==========================================================

for message in st.session_state["ai_chat_messages"]:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message.get("sql"):

            with st.expander("View generated SQL"):

                st.code(
                    message["sql"],
                    language="sql"
                )

        if message.get("results") is not None:

            st.markdown("**Query Results**")

            st.dataframe(
                message["results"],
                use_container_width=True,
                hide_index=True
            )

        if message.get("error"):

            st.error(message["error"])


# ==========================================================
# 11. CHAT INPUT
# ==========================================================

user_question = st.chat_input(
    "Ask a question about your dataset..."
)


# ==========================================================
# 12. PROCESS USER QUESTION
# ==========================================================

if user_question:

    st.session_state["ai_chat_messages"].append({
        "role": "user",
        "content": user_question
    })

    with st.chat_message("user"):

        st.markdown(user_question)

    with st.chat_message("assistant"):

        try:

            # ------------------------------------------------
            # Generate SQL
            # ------------------------------------------------

            with st.spinner("Analyzing your question with Groq AI..."):

                schema_df = get_schema()

                schema_text = schema_df.to_string(index=False)

                generated_sql = generate_sql(
                    question=user_question,
                    schema=schema_text
                )

            # ------------------------------------------------
            # Validate SQL
            # ------------------------------------------------

            with st.spinner("Validating generated SQL..."):

                validated_sql = validate_sql(generated_sql)

            # ------------------------------------------------
            # Execute SQL
            # ------------------------------------------------

            with st.spinner("Executing query using DuckDB..."):

                query_results = execute_query(validated_sql)

            st.success("Query executed successfully!")

            # ------------------------------------------------
            # Display SQL
            # ------------------------------------------------

            with st.expander("View generated SQL"):

                st.code(
                    validated_sql,
                    language="sql"
                )

            # ------------------------------------------------
            # Display results
            # ------------------------------------------------

            st.markdown("### 📊 Query Results")

            st.dataframe(
                query_results,
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                f"{len(query_results):,} result rows returned."
            )

            # ------------------------------------------------
            # Generate insights
            # ------------------------------------------------

            st.markdown("### 🧠 AI Insights")

            if query_results.empty:

                insight = (
                    "The query executed successfully, "
                    "but no matching records were found."
                )

            else:

                with st.spinner("Generating AI insights..."):

                    result_text = query_results.head(50).to_string(
                        index=False
                    )

                    if len(query_results) > 50:

                        result_text += (
                            "\nOnly the first 50 rows are included "
                            "in the AI explanation context."
                        )

                    insight = generate_insights(
                        question=user_question,
                        results=result_text
                    )

            st.markdown(insight)

            # ------------------------------------------------
            # Save assistant response
            # ------------------------------------------------

            st.session_state["ai_chat_messages"].append({
                "role": "assistant",
                "content": insight,
                "sql": validated_sql,
                "results": query_results.copy()
            })

        except Exception as error:

            error_message = str(error)

            st.error("Unable to complete the analysis.")

            st.warning(
                "Please check your question, dataset, Groq connection "
                "or SQL validation."
            )

            with st.expander("Technical error details"):

                st.code(error_message)

            st.session_state["ai_chat_messages"].append({
                "role": "assistant",
                "content": "I could not complete that analysis.",
                "error": error_message
            })


# ==========================================================
# 13. CLEAR CHAT
# ==========================================================

if st.session_state["ai_chat_messages"]:

    st.divider()

    if st.button(
        "🗑️ Clear Chat History"
    ):

        st.session_state["ai_chat_messages"] = []

        st.rerun()


# ==========================================================
# 14. FOOTER
# ==========================================================

st.divider()

st.caption(
    "DataPilot AI | AI Analyst Chat | Powered by Groq and DuckDB"
)
