
import pandas as pd
import plotly.express as px


CHART_TYPES = [
    "Auto",
    "Bar Chart",
    "Line Chart",
    "Pie Chart",
    "Donut Chart",
    "Histogram",
    "Scatter Plot",
    "Correlation Heatmap",
]


def get_chart_recommendations(df):
    """Suggest chart types based on dataset columns."""

    numeric_columns = df.select_dtypes(include="number").columns.tolist()

    categorical_columns = [
        col for col in df.columns
        if col not in numeric_columns
    ]

    recommendations = []

    if categorical_columns and numeric_columns:
        recommendations.append("Bar Chart")
        recommendations.append("Pie Chart")

    if len(numeric_columns) >= 2:
        recommendations.append("Scatter Plot")
        recommendations.append("Correlation Heatmap")

    if numeric_columns:
        recommendations.append("Histogram")

    if categorical_columns and numeric_columns:
        recommendations.append("Line Chart")

    return list(dict.fromkeys(recommendations))


def create_chart(
    df,
    chart_type="Auto",
    x=None,
    y=None,
    color=None,
    title=None
):
    """Create an interactive Plotly visualization."""

    if df is None or df.empty:
        raise ValueError("No data available for visualization.")

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    if chart_type == "Auto":
        if x is None:
            categorical_columns = [
                col for col in df.columns
                if col not in numeric_columns
            ]

            if categorical_columns:
                x = categorical_columns[0]
            elif numeric_columns:
                x = numeric_columns[0]

        if y is None and numeric_columns:
            y = numeric_columns[0]

        if x in numeric_columns and len(numeric_columns) >= 2:
            chart_type = "Scatter Plot"
            y = y if y and y != x else numeric_columns[1]

        elif x in numeric_columns:
            chart_type = "Histogram"

        elif x and y:
            chart_type = "Bar Chart"

        else:
            chart_type = "Histogram"

    if chart_type == "Correlation Heatmap":
        if len(numeric_columns) < 2:
            raise ValueError(
                "Heatmap requires at least two numeric columns."
            )

        correlation = df[numeric_columns].corr()

        fig = px.imshow(
            correlation,
            text_auto=".2f",
            aspect="auto",
            color_continuous_scale="RdBu_r",
            title=title or "Correlation Heatmap"
        )

    elif chart_type == "Histogram":
        if x is None:
            if not numeric_columns:
                raise ValueError(
                    "Histogram requires a numeric column."
                )
            x = numeric_columns[0]

        fig = px.histogram(
            df,
            x=x,
            color=color,
            title=title or f"Distribution of {x}",
            marginal="box"
        )

    elif chart_type == "Bar Chart":
        if not x or not y:
            raise ValueError(
                "Bar chart requires X and Y columns."
            )

        if y not in numeric_columns:
            raise ValueError(
                "Bar chart Y column must be numeric."
            )

        fig = px.bar(
            df,
            x=x,
            y=y,
            color=color,
            title=title or f"{y} by {x}",
            barmode="group"
        )

    elif chart_type == "Line Chart":
        if not x or not y:
            raise ValueError(
                "Line chart requires X and Y columns."
            )

        if y not in numeric_columns:
            raise ValueError(
                "Line chart Y column must be numeric."
            )

        fig = px.line(
            df,
            x=x,
            y=y,
            color=color,
            markers=True,
            title=title or f"{y} Trend"
        )

    elif chart_type in ["Pie Chart", "Donut Chart"]:
        if not x:
            raise ValueError(
                "Pie chart requires a category column."
            )

        if y:
            if y not in numeric_columns:
                raise ValueError(
                    "Pie chart values must be numeric."
                )

            chart_data = df.groupby(
                x, as_index=False
            )[y].sum()

        else:
            chart_data = df[x].value_counts().reset_index()
            chart_data.columns = [x, "Count"]
            y = "Count"

        fig = px.pie(
            chart_data,
            names=x,
            values=y,
            hole=0.45 if chart_type == "Donut Chart" else 0,
            title=title or f"{y} by {x}"
        )

    elif chart_type == "Scatter Plot":
        if not x or not y:
            raise ValueError(
                "Scatter plot requires X and Y columns."
            )

        if x not in numeric_columns or y not in numeric_columns:
            raise ValueError(
                "Scatter plot requires two numeric columns."
            )

        fig = px.scatter(
            df,
            x=x,
            y=y,
            color=color,
            title=title or f"{y} vs {x}",
            trendline="ols" if len(df) >= 3 else None
        )

    else:
        raise ValueError("Unsupported chart type.")

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111827",
        plot_bgcolor="#111827",
        font=dict(
            family="Arial",
            color="#E5E7EB",
            size=12
        ),
        title_font_size=20,
        margin=dict(l=30, r=30, t=65, b=30),
        legend_title_text=""
    )

    fig.update_xaxes(
        showgrid=True,
        gridcolor="#273449"
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor="#273449"
    )

    return fig
