import pandas as pd
import pytest

from src.visualization import create_chart, get_chart_recommendations


@pytest.fixture
def sample_dataframe():
    return pd.DataFrame({
        "Product": ["Laptop", "Mobile", "Tablet"],
        "Sales": [50000, 30000, 20000],
        "Profit": [10000, 5000, 3000],
    })


def test_chart_recommendations_include_supported_chart_types(
    sample_dataframe,
):
    recommendations = get_chart_recommendations(sample_dataframe)

    assert "Bar Chart" in recommendations
    assert "Scatter Plot" in recommendations
    assert "Correlation Heatmap" in recommendations
    assert len(recommendations) == len(set(recommendations))


@pytest.mark.parametrize(
    ("chart_type", "x", "y"),
    [
        ("Bar Chart", "Product", "Sales"),
        ("Pie Chart", "Product", "Sales"),
        ("Scatter Plot", "Sales", "Profit"),
    ],
)
def test_create_chart_returns_plotly_figure(
    sample_dataframe,
    chart_type,
    x,
    y,
):
    figure = create_chart(
        sample_dataframe,
        chart_type=chart_type,
        x=x,
        y=y,
    )

    assert figure.data


def test_create_chart_rejects_invalid_numeric_axis(sample_dataframe):
    with pytest.raises(ValueError, match="must be numeric"):
        create_chart(
            sample_dataframe,
            chart_type="Bar Chart",
            x="Sales",
            y="Product",
        )
