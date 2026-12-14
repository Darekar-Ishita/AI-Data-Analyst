
import csv
import io

import pandas as pd
from openpyxl import load_workbook


def _validate_column_names(columns):
    if not columns or any(
        column is None or pd.isna(column) or not str(column).strip()
        for column in columns
    ):
        raise ValueError("Column names cannot be empty.")

    if not pd.Index(columns).is_unique:
        raise ValueError("Duplicate column names detected.")


def load_dataset(uploaded_file):
    """Load CSV or XLSX files into Pandas."""

    file_bytes = uploaded_file.getvalue()
    filename = uploaded_file.name.lower()

    if filename.endswith(".csv"):
        reader = csv.reader(
            io.StringIO(file_bytes.decode("utf-8-sig"), newline="")
        )
        headers = next((row for row in reader if row), [])
        _validate_column_names(headers)
        df = pd.read_csv(io.BytesIO(file_bytes))

    elif filename.endswith(".xlsx"):
        workbook = load_workbook(
            io.BytesIO(file_bytes),
            read_only=True,
            data_only=True
        )

        try:
            worksheet = workbook.worksheets[0]
            headers = next(
                worksheet.iter_rows(
                    min_row=1,
                    max_row=1,
                    values_only=True
                ),
                ()
            )
        finally:
            workbook.close()

        _validate_column_names(headers)
        df = pd.read_excel(
            io.BytesIO(file_bytes),
            engine="openpyxl"
        )

    else:
        raise ValueError(
            "Only CSV and XLSX files are supported."
        )

    if df.empty:
        raise ValueError("The uploaded dataset is empty.")

    if len(df.columns) > 100:
        raise ValueError("Maximum 100 columns allowed.")

    return df
