
import pandas as pd


def analyze_dataframe(df, operation, column=None):

    if operation == "summary":
        return df.describe(include="all").to_string()

    elif operation == "missing_values":
        return df.isna().sum().to_string()

    elif operation == "duplicates":
        return str(df.duplicated().sum())

    elif operation == "value_counts":

        if column not in df.columns:
            raise ValueError("Invalid column name.")

        return df[column].value_counts().to_string()

    elif operation == "correlation":
        numeric_df = df.select_dtypes(include="number")
        return numeric_df.corr().to_string()

    else:
        raise ValueError("Unsupported analysis operation.")
