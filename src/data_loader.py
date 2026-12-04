
import io
import pandas as pd


def load_dataset(uploaded_file):
    """Load CSV or XLSX files into Pandas."""

    file_bytes = uploaded_file.getvalue()
    filename = uploaded_file.name.lower()

    if filename.endswith(".csv"):
        df = pd.read_csv(io.BytesIO(file_bytes))

    elif filename.endswith(".xlsx"):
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

    if not df.columns.is_unique:
        raise ValueError("Duplicate column names detected.")

    if any(not str(col).strip() for col in df.columns):
        raise ValueError("Column names cannot be empty.")

    return df
