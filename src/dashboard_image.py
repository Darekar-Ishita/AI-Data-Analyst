from io import BytesIO
import math
import textwrap

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont


_WIDTH = 1600
_HEIGHT = 1200
_COLORS = {
    "background": "#0B1120",
    "panel": "#152238",
    "panel_border": "#263B5B",
    "header": "#1D3760",
    "accent": "#4F8DF7",
    "accent_light": "#71C7F0",
    "positive": "#32C8A0",
    "negative": "#F26B78",
    "text": "#F3F6FC",
    "muted": "#A7B4C8",
    "grid": "#34445D",
}


def _font(size):
    return ImageFont.load_default(size=size)


def _display_text(value, max_length):
    text = str(value)
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


def _format_number(value):
    value = float(value)
    if abs(value) >= 1_000_000:
        return f"{value / 1_000_000:,.1f}M"
    if abs(value) >= 10_000:
        return f"{value / 1_000:,.1f}K"
    return f"{value:,.1f}"


def _panel(draw, box, title):
    left, top, right, bottom = box
    draw.rounded_rectangle(
        box,
        radius=18,
        fill=_COLORS["panel"],
        outline=_COLORS["panel_border"],
        width=2,
    )
    draw.text(
        (left + 24, top + 18),
        title,
        font=_font(23),
        fill=_COLORS["text"],
    )
    draw.line(
        (left + 24, top + 54, right - 24, top + 54),
        fill=_COLORS["grid"],
        width=2,
    )


def _numeric_columns(dataframe):
    return dataframe.select_dtypes(include="number").columns.tolist()


def _metric_column(dataframe, numeric_columns):
    preferred_terms = ("revenue", "sales", "profit", "amount", "total")
    for term in preferred_terms:
        for column in numeric_columns:
            if term in str(column).lower():
                return column
    return numeric_columns[0] if numeric_columns else None


def _date_column(dataframe):
    for column in dataframe.columns:
        values = dataframe[column]
        if pd.api.types.is_datetime64_any_dtype(values):
            parsed = pd.to_datetime(values, errors="coerce")
        elif (
            pd.api.types.is_object_dtype(values.dtype)
            or pd.api.types.is_string_dtype(values.dtype)
        ):
            name = str(column).lower()
            if not any(
                hint in name
                for hint in ("date", "time", "month", "period")
            ):
                continue
            parsed = pd.to_datetime(values, errors="coerce")
        else:
            continue

        valid_ratio = float(parsed.notna().mean()) if len(parsed) else 0
        if valid_ratio >= 0.8 and parsed.nunique(dropna=True) > 1:
            return column, parsed

    return None, None


def _category_column(dataframe, numeric_columns, date_column):
    categories = [
        column
        for column in dataframe.columns
        if column not in numeric_columns and column != date_column
    ]
    categories = [
        column
        for column in categories
        if 1 < dataframe[column].nunique(dropna=True)
    ]

    preferred_terms = ("category", "product", "region", "channel")
    for term in preferred_terms:
        for column in categories:
            if term in str(column).lower():
                return column

    return min(
        categories,
        key=lambda column: dataframe[column].nunique(dropna=True),
        default=None,
    )


def _draw_empty_message(draw, box, message):
    left, top, right, bottom = box
    message = _display_text(message, 70)
    draw.text(
        (left + 28, (top + bottom) // 2),
        message,
        font=_font(17),
        fill=_COLORS["muted"],
    )


def _draw_category_bars(
    draw,
    box,
    dataframe,
    category_column,
    metric_column,
):
    left, top, right, bottom = box
    if category_column is None:
        _draw_empty_message(draw, box, "No categorical column is available.")
        return None

    if metric_column is None:
        grouped = dataframe[category_column].value_counts(dropna=False)
    else:
        values = pd.to_numeric(dataframe[metric_column], errors="coerce")
        chart_data = pd.DataFrame({
            "category": dataframe[category_column].fillna("(Missing)").astype(str),
            "value": values,
        }).dropna(subset=["value"])
        grouped = chart_data.groupby("category")["value"].sum()

    grouped = grouped.sort_values(ascending=False).head(8)
    if grouped.empty:
        _draw_empty_message(draw, box, "No usable category values to chart.")
        return None

    chart_left = left + 205
    chart_right = right - 38
    first_y = top + 78
    row_height = min(36, (bottom - first_y - 20) // len(grouped))
    max_value = max(abs(float(value)) for value in grouped)
    max_value = max_value or 1
    has_negative = any(float(value) < 0 for value in grouped)
    zero_x = (
        chart_left + (chart_right - chart_left) // 2
        if has_negative
        else chart_left
    )
    available_width = (
        min(zero_x - chart_left, chart_right - zero_x)
        if has_negative
        else chart_right - chart_left
    )

    for index, (label, value) in enumerate(grouped.items()):
        center_y = first_y + index * row_height + row_height // 2
        draw.text(
            (left + 24, center_y - 10),
            _display_text(label, 22),
            font=_font(15),
            fill=_COLORS["muted"],
        )
        bar_width = max(
            2,
            int(abs(float(value)) / max_value * max(available_width - 75, 1)),
        )
        if float(value) < 0:
            bar_box = (zero_x - bar_width, center_y - 9, zero_x, center_y + 9)
            bar_color = _COLORS["negative"]
        else:
            bar_box = (zero_x, center_y - 9, zero_x + bar_width, center_y + 9)
            bar_color = _COLORS["accent"]
        draw.rounded_rectangle(bar_box, radius=8, fill=bar_color)
        value_x = min(bar_box[2] + 8, chart_right - 62)
        draw.text(
            (value_x, center_y - 9),
            _format_number(value),
            font=_font(14),
            fill=_COLORS["text"],
        )

    if has_negative:
        draw.line(
            (zero_x, first_y - 8, zero_x, bottom - 20),
            fill=_COLORS["grid"],
            width=1,
        )

    return grouped


def _draw_line_chart(draw, box, dates, values, metric_column):
    left, top, right, bottom = box
    if dates is None or metric_column is None:
        _draw_empty_message(
            draw,
            box,
            "A date column and numeric metric are needed for a time trend.",
        )
        return None

    numeric_values = pd.to_numeric(values, errors="coerce")
    trend_data = pd.DataFrame({
        "date": dates,
        "value": numeric_values,
    }).dropna()

    if trend_data.empty:
        _draw_empty_message(draw, box, "No valid date and metric pairs.")
        return None

    trend_data["period"] = trend_data["date"].dt.to_period("M").astype(str)
    trend = trend_data.groupby("period", sort=True)["value"].sum()
    if trend.empty:
        _draw_empty_message(draw, box, "No time-trend values are available.")
        return None

    chart_left = left + 58
    chart_right = right - 35
    chart_top = top + 82
    chart_bottom = bottom - 52
    draw.line(
        (chart_left, chart_bottom, chart_right, chart_bottom),
        fill=_COLORS["grid"],
        width=2,
    )
    draw.line(
        (chart_left, chart_top, chart_left, chart_bottom),
        fill=_COLORS["grid"],
        width=2,
    )

    data_values = [float(value) for value in trend.tolist()]
    minimum = min(data_values)
    maximum = max(data_values)
    value_range = maximum - minimum or 1
    points = []
    for index, value in enumerate(data_values):
        x = (
            chart_left
            if len(data_values) == 1
            else chart_left
            + index * (chart_right - chart_left) / (len(data_values) - 1)
        )
        y = chart_bottom - (
            (value - minimum) / value_range
        ) * (chart_bottom - chart_top)
        points.append((int(x), int(y)))

    if len(points) > 1:
        draw.line(points, fill=_COLORS["accent_light"], width=4)
    for point in points:
        draw.ellipse(
            (point[0] - 6, point[1] - 6, point[0] + 6, point[1] + 6),
            fill=_COLORS["positive"],
        )

    draw.text(
        (chart_left, chart_bottom + 12),
        trend.index[0],
        font=_font(14),
        fill=_COLORS["muted"],
    )
    last_label = trend.index[-1]
    label_width = draw.textbbox((0, 0), last_label, font=_font(14))[2]
    draw.text(
        (chart_right - label_width, chart_bottom + 12),
        last_label,
        font=_font(14),
        fill=_COLORS["muted"],
    )

    return trend


def _draw_histogram(draw, box, dataframe, metric_column):
    left, top, right, bottom = box
    if metric_column is None:
        _draw_empty_message(draw, box, "No numeric metric is available.")
        return None

    values = pd.to_numeric(
        dataframe[metric_column],
        errors="coerce",
    ).replace([float("inf"), float("-inf")], np.nan).dropna()
    if values.empty:
        _draw_empty_message(draw, box, "No usable numeric values to chart.")
        return None

    counts, edges = np.histogram(
        values.to_numpy(dtype=float),
        bins=min(10, max(4, int(math.sqrt(len(values))))),
    )
    chart_left = left + 60
    chart_right = right - 34
    chart_top = top + 82
    chart_bottom = bottom - 52
    max_count = max(int(count) for count in counts) or 1
    slot_width = (chart_right - chart_left) / len(counts)

    draw.line(
        (chart_left, chart_bottom, chart_right, chart_bottom),
        fill=_COLORS["grid"],
        width=2,
    )
    for index, count in enumerate(counts):
        bar_height = int(
            (int(count) / max_count) * (chart_bottom - chart_top)
        )
        x0 = int(chart_left + index * slot_width + 5)
        x1 = int(chart_left + (index + 1) * slot_width - 5)
        draw.rounded_rectangle(
            (x0, chart_bottom - bar_height, x1, chart_bottom),
            radius=6,
            fill=_COLORS["accent"],
        )

    draw.text(
        (chart_left, chart_bottom + 12),
        _format_number(edges[0]),
        font=_font(14),
        fill=_COLORS["muted"],
    )
    max_label = _format_number(edges[-1])
    max_label_width = draw.textbbox((0, 0), max_label, font=_font(14))[2]
    draw.text(
        (chart_right - max_label_width, chart_bottom + 12),
        max_label,
        font=_font(14),
        fill=_COLORS["muted"],
    )

    return values


def _draw_correlation_heatmap(draw, box, dataframe, numeric_columns):
    left, top, right, bottom = box
    if len(numeric_columns) < 2:
        _draw_empty_message(
            draw,
            box,
            "At least two numeric columns are needed for correlation.",
        )
        return None

    columns = numeric_columns[:5]
    correlation = dataframe[columns].corr()
    label_width = 132
    grid_left = left + label_width
    cell_width = min(92, (right - grid_left - 26) // len(columns))
    cell_height = min(43, (bottom - top - 100) // len(columns))
    grid_top = top + 77

    for column_index, column in enumerate(columns):
        x = grid_left + column_index * cell_width
        draw.text(
            (x + 3, top + 59),
            _display_text(column, 11),
            font=_font(12),
            fill=_COLORS["muted"],
        )

    for row_index, row_name in enumerate(columns):
        y = grid_top + row_index * cell_height
        draw.text(
            (left + 22, y + 11),
            _display_text(row_name, 16),
            font=_font(14),
            fill=_COLORS["muted"],
        )
        for column_index, column in enumerate(columns):
            value = correlation.loc[row_name, column]
            value = 0.0 if pd.isna(value) else float(value)
            if value >= 0:
                color = (
                    int(32 + 35 * (1 - value)),
                    int(89 + 100 * value),
                    int(139 + 75 * value),
                )
            else:
                strength = abs(value)
                color = (
                    int(65 + 165 * strength),
                    int(75 + 40 * (1 - strength)),
                    int(105 + 35 * (1 - strength)),
                )
            x = grid_left + column_index * cell_width
            draw.rounded_rectangle(
                (x + 2, y + 2, x + cell_width - 4, y + cell_height - 4),
                radius=5,
                fill=color,
            )
            cell_label = f"{value:.2f}"
            label_box = draw.textbbox(
                (0, 0),
                cell_label,
                font=_font(13),
            )
            label_x = x + (cell_width - (label_box[2] - label_box[0])) // 2
            draw.text(
                (label_x, y + 12),
                cell_label,
                font=_font(13),
                fill=_COLORS["text"],
            )

    return correlation


def _key_trends(
    dataframe,
    category_column,
    metric_column,
    category_totals,
    date_trend,
    numeric_columns,
    date_column,
):
    trends = []

    if category_totals is not None and not category_totals.empty:
        top_category = category_totals.index[0]
        top_value = float(category_totals.iloc[0])
        category_label = _display_text(top_category, 32)
        if metric_column is None:
            trends.append(
                f"Most frequent {category_column}: {category_label} "
                f"({int(top_value):,} records)."
            )
        else:
            trends.append(
                f"Top {category_column} by {metric_column}: "
                f"{category_label} ({_format_number(top_value)})."
            )

    if date_trend is not None and len(date_trend) >= 2:
        first_value = float(date_trend.iloc[0])
        last_value = float(date_trend.iloc[-1])
        direction = "increased" if last_value >= first_value else "decreased"
        if first_value:
            change = (last_value - first_value) / abs(first_value) * 100
            trends.append(
                f"{metric_column} {direction} by {change:+.1f}% "
                "from the first to last month shown."
            )
        else:
            trends.append(
                f"{metric_column} {direction} from the first to last "
                "month shown."
            )
    elif date_column is None:
        trends.append(
            "No date column was detected; a time-based trend is not shown."
        )

    if len(numeric_columns) >= 2:
        correlation = dataframe[numeric_columns[:5]].corr()
        pairs = []
        for first_index, first_column in enumerate(correlation.columns):
            for second_column in correlation.columns[first_index + 1:]:
                value = correlation.loc[first_column, second_column]
                if pd.notna(value):
                    pairs.append(
                        (abs(float(value)), first_column, second_column,
                         float(value))
                    )
        if pairs:
            _, first, second, value = max(pairs)
            trends.append(
                f"Strongest numeric association: {first} and {second} "
                f"(correlation {value:+.2f}; association is not causation)."
            )

    trends.append(
        f"Data quality: {int(dataframe.isna().sum().sum()):,} missing "
        f"cells and {int(dataframe.duplicated().sum()):,} duplicate rows."
    )
    return trends[:4]


def create_dashboard_png(dataframe, dataset_name="Uploaded dataset"):
    """Create a one-page PNG summary of metrics, charts, and trends."""

    if not isinstance(dataframe, pd.DataFrame) or dataframe.empty:
        raise ValueError("A non-empty dataset is required to export a dashboard.")

    numeric_columns = _numeric_columns(dataframe)
    metric_column = _metric_column(dataframe, numeric_columns)
    date_column, dates = _date_column(dataframe)
    category_column = _category_column(
        dataframe,
        numeric_columns,
        date_column,
    )

    image = Image.new(
        "RGB",
        (_WIDTH, _HEIGHT),
        _COLORS["background"],
    )
    draw = ImageDraw.Draw(image)

    draw.rounded_rectangle(
        (34, 28, _WIDTH - 34, 116),
        radius=18,
        fill=_COLORS["header"],
    )
    draw.text(
        (62, 48),
        "DataPilot AI | Dataset Insights",
        font=_font(34),
        fill=_COLORS["text"],
    )
    draw.text(
        (64, 88),
        _display_text(dataset_name, 90),
        font=_font(16),
        fill=_COLORS["muted"],
    )

    missing_count = int(dataframe.isna().sum().sum())
    duplicate_count = int(dataframe.duplicated().sum())
    card_y0, card_y1 = 138, 248
    card_gap = 18
    card_width = (_WIDTH - 68 - card_gap * 3) // 4
    kpis = [
        ("Records", f"{len(dataframe):,}"),
        ("Columns", f"{len(dataframe.columns):,}"),
        ("Missing cells", f"{missing_count:,}"),
        ("Duplicate rows", f"{duplicate_count:,}"),
    ]
    for index, (label, value) in enumerate(kpis):
        x0 = 34 + index * (card_width + card_gap)
        x1 = x0 + card_width
        draw.rounded_rectangle(
            (x0, card_y0, x1, card_y1),
            radius=16,
            fill=_COLORS["panel"],
            outline=_COLORS["panel_border"],
            width=2,
        )
        draw.text(
            (x0 + 20, card_y0 + 18),
            label,
            font=_font(17),
            fill=_COLORS["muted"],
        )
        draw.text(
            (x0 + 20, card_y0 + 52),
            value,
            font=_font(32),
            fill=_COLORS["text"],
        )

    gap = 22
    panel_width = (_WIDTH - 68 - gap) // 2
    left_x = 34
    right_x = left_x + panel_width + gap
    top_row = (left_x, 270, left_x + panel_width, 570)
    top_right = (right_x, 270, right_x + panel_width, 570)
    bottom_left = (left_x, 592, left_x + panel_width, 892)
    bottom_right = (right_x, 592, right_x + panel_width, 892)

    _panel(
        draw,
        top_row,
        f"{metric_column or 'Records'} by {category_column or 'category'}",
    )
    category_totals = _draw_category_bars(
        draw,
        top_row,
        dataframe,
        category_column,
        metric_column,
    )

    _panel(
        draw,
        top_right,
        f"Monthly trend: {metric_column or 'record count'}",
    )
    date_trend = _draw_line_chart(
        draw,
        top_right,
        dates,
        dataframe[metric_column] if metric_column is not None else None,
        metric_column,
    )
    if metric_column is None and dates is not None:
        date_trend = _draw_line_chart(
            draw,
            top_right,
            dates,
            pd.Series(1, index=dataframe.index),
            "Record count",
        )

    _panel(
        draw,
        bottom_left,
        f"Distribution: {metric_column or 'numeric data'}",
    )
    _draw_histogram(draw, bottom_left, dataframe, metric_column)

    _panel(draw, bottom_right, "Numeric correlation")
    _draw_correlation_heatmap(
        draw,
        bottom_right,
        dataframe,
        numeric_columns,
    )

    trend_box = (34, 914, _WIDTH - 34, _HEIGHT - 28)
    _panel(draw, trend_box, "Important trends")
    trends = _key_trends(
        dataframe,
        category_column,
        metric_column,
        category_totals,
        date_trend,
        numeric_columns,
        date_column,
    )
    for index, trend in enumerate(trends):
        line = textwrap.shorten(trend, width=145, placeholder="...")
        y = trend_box[1] + 68 + index * 42
        draw.ellipse(
            (trend_box[0] + 26, y + 6, trend_box[0] + 38, y + 18),
            fill=_COLORS["accent_light"],
        )
        draw.text(
            (trend_box[0] + 52, y),
            line,
            font=_font(17),
            fill=_COLORS["text"],
        )

    output = BytesIO()
    image.save(output, format="PNG", optimize=True)
    return output.getvalue()
