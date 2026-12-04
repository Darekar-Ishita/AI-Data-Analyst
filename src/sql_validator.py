
import sqlglot
from sqlglot import exp


BLOCKED_FUNCTIONS = {
    "read_csv",
    "read_csv_auto",
    "read_parquet",
    "read_json",
    "read_text",
    "read_blob",
    "parquet_scan",
    "csv_scan",
    "glob",
    "query",
    "query_table",
    "sqlite_scan",
    "postgres_scan"
}


def validate_sql(query):
    """Validate SQL before executing it against DuckDB."""

    if not isinstance(query, str) or not query.strip():
        raise ValueError("SQL query cannot be empty.")

    try:
        statements = sqlglot.parse(query, read="duckdb")
    except sqlglot.errors.ParseError as error:
        raise ValueError("Invalid SQL syntax.") from error

    if len(statements) != 1 or statements[0] is None:
        raise ValueError("Only one SQL statement is allowed.")

    parsed = statements[0]

    # Allow SELECT queries only.
    if not isinstance(parsed, exp.Select):
        raise ValueError("Only SELECT queries are allowed.")

    # Collect Common Table Expression names.
    cte_names = {
        cte.alias_or_name.lower()
        for cte in parsed.find_all(exp.CTE)
    }

    table_count = 0

    for table in parsed.find_all(exp.Table):

        table_count += 1

        # Reject table functions.
        if not isinstance(table.this, exp.Identifier):
            raise ValueError("Table functions are not allowed.")

        # Reject external catalogs and schemas.
        if table.catalog or table.db:
            raise ValueError("External database access is not allowed.")

        table_name = table.name.lower()

        # Only the uploaded dataset and CTEs are permitted.
        if table_name != "dataset" and table_name not in cte_names:
            raise ValueError(
                "Only the uploaded dataset is allowed."
            )

    if table_count == 0:
        raise ValueError(
            "Query must reference the uploaded dataset."
        )

    # Reject restricted SQL functions.
    for node in parsed.walk():

        if isinstance(node, exp.Anonymous):
            if node.name.lower() in BLOCKED_FUNCTIONS:
                raise ValueError("Restricted SQL function.")

    # Apply a default result limit.
    if parsed.args.get("limit") is None:
        parsed = parsed.limit(200)

    return parsed.sql(dialect="duckdb")
