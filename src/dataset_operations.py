import pandas as pd


def append_dataframes(dataframes):
    """Append datasets that contain the same columns."""

    if len(dataframes) < 2:
        raise ValueError("Select at least two datasets to append.")

    columns = list(dataframes[0].columns)
    expected_columns = set(columns)
    if any(set(dataframe.columns) != expected_columns for dataframe in dataframes[1:]):
        raise ValueError(
            "Datasets can only be appended when they have the same columns."
        )

    ordered_dataframes = [
        dataframe.loc[:, columns] for dataframe in dataframes
    ]
    return pd.concat(ordered_dataframes, ignore_index=True)


def join_dataframes(left, right, left_key, right_key, how):
    """Join two datasets using selected columns and a supported join type."""

    if how not in {"left", "inner", "right", "outer"}:
        raise ValueError("Join type must be left, inner, right, or outer.")
    if left_key not in left.columns:
        raise ValueError(f"Left dataset has no column named {left_key!r}.")
    if right_key not in right.columns:
        raise ValueError(f"Right dataset has no column named {right_key!r}.")

    joined = left.merge(
        right,
        how=how,
        left_on=left_key,
        right_on=right_key,
        suffixes=("_left", "_right"),
    )

    columns = []
    used_columns = set()
    for column in joined.columns:
        unique_column = column
        suffix = 2
        while unique_column in used_columns:
            unique_column = f"{column}_{suffix}"
            suffix += 1
        columns.append(unique_column)
        used_columns.add(unique_column)

    joined.columns = columns
    return joined
