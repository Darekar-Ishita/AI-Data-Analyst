
import pytest

from src.sql_validator import validate_sql


def test_valid_query():
    sql = validate_sql(
        "SELECT Product, SUM(Sales) "
        "FROM dataset GROUP BY Product"
    )

    assert "dataset" in sql.lower()
    assert "limit" in sql.lower()


def test_valid_query_with_limit():
    sql = validate_sql(
        "SELECT * FROM dataset LIMIT 10"
    )

    assert "LIMIT 10" in sql.upper()


def test_block_delete():
    with pytest.raises(ValueError):
        validate_sql("DELETE FROM dataset")


def test_block_external_table():
    with pytest.raises(ValueError):
        validate_sql("SELECT * FROM another_table")


def test_block_multiple_statements():
    with pytest.raises(ValueError):
        validate_sql(
            "SELECT * FROM dataset; DROP TABLE dataset"
        )


def test_block_query_without_dataset():
    with pytest.raises(ValueError):
        validate_sql("SELECT 1")


def test_block_empty_query():
    with pytest.raises(ValueError):
        validate_sql("")
