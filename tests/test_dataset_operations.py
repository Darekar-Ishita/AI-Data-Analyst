import pandas as pd
import pytest

from src.dataset_operations import append_dataframes, join_dataframes


def test_append_dataframes_aligns_columns_and_preserves_rows():
    first = pd.DataFrame({
        "id": [1],
        "name": ["Ada"],
    })
    second = pd.DataFrame({
        "name": ["Lin"],
        "id": [2],
    })

    result = append_dataframes([first, second])

    assert result.columns.tolist() == ["id", "name"]
    assert result.to_dict(orient="records") == [
        {"id": 1, "name": "Ada"},
        {"id": 2, "name": "Lin"},
    ]


def test_append_dataframes_rejects_mismatched_columns():
    first = pd.DataFrame({"id": [1], "name": ["Ada"]})
    second = pd.DataFrame({"id": [2], "region": ["West"]})

    with pytest.raises(ValueError, match="same columns"):
        append_dataframes([first, second])


def test_append_dataframes_requires_two_datasets():
    with pytest.raises(ValueError, match="at least two"):
        append_dataframes([pd.DataFrame({"id": [1]})])


@pytest.mark.parametrize(
    ("how", "expected_rows", "expected_left_keys", "expected_right_keys"),
    [
        ("left", 2, [1, 2], [1]),
        ("inner", 1, [1], [1]),
        ("right", 2, [1], [1, 3]),
        ("outer", 3, [1, 2], [1, 3]),
    ],
)
def test_join_dataframes_supports_join_types_and_different_key_names(
    how, expected_rows, expected_left_keys, expected_right_keys
):
    left = pd.DataFrame({
        "customer_id": [1, 2],
        "name": ["Ada", "Lin"],
    })
    right = pd.DataFrame({
        "client_id": [1, 3],
        "region": ["East", "West"],
    })

    result = join_dataframes(
        left,
        right,
        left_key="customer_id",
        right_key="client_id",
        how=how,
    )

    assert len(result) == expected_rows
    assert result["customer_id"].dropna().tolist() == expected_left_keys
    assert result["client_id"].dropna().tolist() == expected_right_keys
    assert "client_id" in result.columns
    assert "region" in result.columns


def test_join_dataframes_suffixes_duplicate_non_key_columns():
    left = pd.DataFrame({"id": [1], "category": ["A"]})
    right = pd.DataFrame({"id": [1], "category": ["B"]})

    result = join_dataframes(left, right, "id", "id", "inner")

    assert result.columns.tolist() == ["id", "category_left", "category_right"]


def test_join_dataframes_rejects_invalid_join_type_or_key():
    left = pd.DataFrame({"id": [1]})
    right = pd.DataFrame({"other_id": [1]})

    with pytest.raises(ValueError, match="Join type"):
        join_dataframes(left, right, "id", "other_id", "cross")

    with pytest.raises(ValueError, match="Left dataset"):
        join_dataframes(left, right, "missing", "other_id", "left")
