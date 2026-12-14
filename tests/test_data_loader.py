import io

import pytest
from openpyxl import Workbook

from src.data_loader import load_dataset


class UploadedFile:
    def __init__(self, name, contents):
        self.name = name
        self._contents = contents

    def getvalue(self):
        return self._contents


def make_xlsx(headers):
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.append(headers)
    worksheet.append(["one"] * len(headers))

    contents = io.BytesIO()
    workbook.save(contents)
    return contents.getvalue()


def test_load_csv():
    uploaded_file = UploadedFile(
        "sales.csv",
        b"Product,Sales\nLaptop,50000\n"
    )

    result = load_dataset(uploaded_file)

    assert result.to_dict(orient="records") == [
        {"Product": "Laptop", "Sales": 50000}
    ]


def test_load_csv_skips_leading_blank_lines():
    uploaded_file = UploadedFile(
        "sales.csv",
        b"\n\nProduct,Sales\nLaptop,50000\n"
    )

    result = load_dataset(uploaded_file)

    assert result.columns.tolist() == ["Product", "Sales"]


@pytest.mark.parametrize(
    "headers",
    [
        b"Name,Name\nleft,right\n",
        b"Name,,Sales\nleft,middle,10\n",
    ],
)
def test_load_csv_rejects_duplicate_or_blank_headers(headers):
    uploaded_file = UploadedFile("invalid.csv", headers)

    with pytest.raises(ValueError, match="Duplicate|empty"):
        load_dataset(uploaded_file)


def test_load_excel_rejects_duplicate_headers():
    uploaded_file = UploadedFile(
        "invalid.xlsx",
        make_xlsx(["Name", "Name"])
    )

    with pytest.raises(ValueError, match="Duplicate"):
        load_dataset(uploaded_file)


def test_load_excel_rejects_blank_headers():
    uploaded_file = UploadedFile(
        "invalid.xlsx",
        make_xlsx(["Name", None])
    )

    with pytest.raises(ValueError, match="empty"):
        load_dataset(uploaded_file)
