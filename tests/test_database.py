
import pytest
import pandas as pd

from src.database import (
    get_database,
    load_dataframe,
    execute_query,
    get_schema,
    get_row_count,
    close_database
)


@pytest.fixture(autouse=True)
def reset_database():
    """Create a fresh in-memory database for every test."""
    close_database()
    yield
    close_database()


@pytest.fixture
def sample_dataframe():
    """Provide sample data for database testing."""
    return pd.DataFrame({
        "Product": ["Laptop", "Mobile", "Tablet"],
        "Sales": [50000, 30000, 20000],
        "Profit": [10000, 5000, 3000]
    })


def test_database_connection():
    con = get_database()

    assert con is not None
    assert con.execute("SELECT 1").fetchone()[0] == 1


def test_load_dataframe(sample_dataframe):
    result = load_dataframe(sample_dataframe)

    assert result is True


def test_execute_query(sample_dataframe):
    load_dataframe(sample_dataframe)

    result = execute_query("SELECT * FROM dataset")

    assert len(result) == 3
    assert "Product" in result.columns


def test_get_schema(sample_dataframe):
    load_dataframe(sample_dataframe)

    schema = get_schema()

    assert "Product" in schema["column_name"].tolist()
    assert "Sales" in schema["column_name"].tolist()


def test_get_row_count(sample_dataframe):
    load_dataframe(sample_dataframe)

    assert get_row_count() == 3


def test_sum_query(sample_dataframe):
    load_dataframe(sample_dataframe)

    result = execute_query(
        "SELECT SUM(Sales) AS total_sales FROM dataset"
    )

    assert result.iloc[0]["total_sales"] == 100000


def test_close_database():
    get_database()

    close_database()

    # A new connection should be created after closing.
    con = get_database()

    assert con is not None

    # The old in-memory dataset should no longer exist.
    with pytest.raises(Exception):
        con.execute("SELECT * FROM dataset")
