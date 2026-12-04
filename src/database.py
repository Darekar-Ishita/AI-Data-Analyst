
import streamlit as st
import duckdb


def get_database():
    """Create or retrieve an in-memory DuckDB connection."""

    if "db_connection" not in st.session_state:
        st.session_state.db_connection = duckdb.connect(":memory:")

    return st.session_state.db_connection


def load_dataframe(df):
    """Load uploaded Pandas DataFrame into DuckDB."""

    con = get_database()
    con.register("temp_upload", df)

    try:
        con.execute("""
            CREATE OR REPLACE TABLE dataset AS
            SELECT * FROM temp_upload
        """)
    finally:
        con.unregister("temp_upload")

    return True


def execute_query(query):
    """Execute SQL and return results as a DataFrame."""

    con = get_database()
    return con.execute(query).df()


def get_schema():
    """Get uploaded dataset schema."""

    con = get_database()
    return con.execute("DESCRIBE dataset").df()


def get_row_count():
    """Get total number of records."""

    con = get_database()
    return con.execute(
        "SELECT COUNT(*) FROM dataset"
    ).fetchone()[0]


def close_database():
    """Close the database connection."""

    if "db_connection" in st.session_state:
        st.session_state.db_connection.close()
        del st.session_state.db_connection
