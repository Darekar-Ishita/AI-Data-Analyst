from io import BytesIO

import pandas as pd
from PIL import Image

from src.dashboard_image import _date_column, create_dashboard_png


def test_dashboard_png_contains_a_complete_summary_image():
    dataframe = pd.DataFrame({
        "OrderDate": pd.to_datetime([
            "2025-01-01",
            "2025-02-01",
            "2025-03-01",
            "2025-04-01",
        ]),
        "Product": ["Laptop", "Phone", "Laptop", "Phone"],
        "Revenue": [1200, 800, 2400, 1600],
        "Profit": [400, 300, 800, 600],
    })

    image_bytes = create_dashboard_png(dataframe, "test-sales.csv")
    image = Image.open(BytesIO(image_bytes))

    assert image.format == "PNG"
    assert image.size == (1600, 1200)


def test_dashboard_png_handles_datasets_without_dates():
    dataframe = pd.DataFrame({
        "Product": ["A", "B", "A"],
        "Value": [10, 20, 30],
    })

    image_bytes = create_dashboard_png(dataframe)
    image = Image.open(BytesIO(image_bytes))

    assert image.format == "PNG"


def test_date_detection_supports_pandas_string_columns():
    dataframe = pd.DataFrame({
        "OrderDate": pd.Series(
            ["2025-01-01", "2025-02-01", "2025-03-01"],
            dtype="string",
        ),
        "Product": ["A", "B", "A"],
    })

    column, dates = _date_column(dataframe)

    assert column == "OrderDate"
    assert dates.notna().all()
