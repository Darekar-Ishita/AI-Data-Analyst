import math

import pandas as pd


def _validate_change_percent(value, label):
    try:
        change_percent = float(value)
    except (TypeError, ValueError) as error:
        raise ValueError(f"{label} must be a number.") from error

    if not math.isfinite(change_percent):
        raise ValueError(f"{label} must be a finite number.")

    if change_percent < -100:
        raise ValueError(f"{label} cannot be less than -100%.")

    return change_percent


def _numeric_series(dataframe, column):
    if column not in dataframe.columns:
        raise ValueError(f"Column '{column}' was not found.")

    values = pd.to_numeric(dataframe[column], errors="coerce")
    return values.replace([float("inf"), float("-inf")], pd.NA)


def calculate_metric_scenario(
    dataframe,
    metric_column,
    change_percent,
    aggregation="sum",
):
    """Calculate a percentage scenario for a numeric metric."""

    if aggregation not in ("sum", "mean"):
        raise ValueError("Aggregation must be 'sum' or 'mean'.")

    change_percent = _validate_change_percent(
        change_percent,
        "Metric change",
    )
    values = _numeric_series(dataframe, metric_column).dropna()

    if values.empty:
        raise ValueError(
            f"Column '{metric_column}' has no usable numeric values."
        )

    baseline = float(values.sum() if aggregation == "sum" else values.mean())
    scenario_value = baseline * (1 + change_percent / 100)

    return {
        "mode": "generic_metric",
        "metric_column": str(metric_column),
        "aggregation": aggregation,
        "baseline": baseline,
        "scenario": scenario_value,
        "change": scenario_value - baseline,
        "change_percent": change_percent,
        "rows_used": int(values.size),
        "total_rows": int(len(dataframe)),
        "assumption": (
            f"The {aggregation} of '{metric_column}' changes by "
            f"{change_percent:g}%; all other factors remain unchanged."
        ),
    }


def calculate_revenue_profit_scenario(
    dataframe,
    price_column,
    quantity_column=None,
    cost_column=None,
    price_change_percent=0,
    quantity_change_percent=0,
    cost_change_percent=0,
):
    """Calculate revenue and, when costs are supplied, profit scenarios."""

    price_change_percent = _validate_change_percent(
        price_change_percent,
        "Price change",
    )
    quantity_change_percent = _validate_change_percent(
        quantity_change_percent,
        "Quantity change",
    )
    cost_change_percent = _validate_change_percent(
        cost_change_percent,
        "Cost change",
    )

    prices = _numeric_series(dataframe, price_column)
    quantities = (
        _numeric_series(dataframe, quantity_column)
        if quantity_column is not None
        else pd.Series(1.0, index=dataframe.index)
    )
    costs = (
        _numeric_series(dataframe, cost_column)
        if cost_column is not None
        else None
    )

    valid_rows = prices.notna() & quantities.notna()
    if costs is not None:
        valid_rows &= costs.notna()

    prices = prices.loc[valid_rows].astype(float)
    quantities = quantities.loc[valid_rows].astype(float)

    if prices.empty:
        raise ValueError(
            "No rows have usable values for the selected columns."
        )

    price_factor = 1 + price_change_percent / 100
    quantity_factor = 1 + quantity_change_percent / 100
    baseline_revenue = float((prices * quantities).sum())
    scenario_revenue = float(
        (prices * price_factor * quantities * quantity_factor).sum()
    )

    result = {
        "mode": "revenue_profit",
        "price_column": str(price_column),
        "quantity_column": (
            str(quantity_column) if quantity_column is not None else None
        ),
        "cost_column": (
            str(cost_column) if cost_column is not None else None
        ),
        "price_change_percent": price_change_percent,
        "quantity_change_percent": quantity_change_percent,
        "cost_change_percent": cost_change_percent,
        "baseline_revenue": baseline_revenue,
        "scenario_revenue": scenario_revenue,
        "revenue_change": scenario_revenue - baseline_revenue,
        "rows_used": int(prices.size),
        "total_rows": int(len(dataframe)),
        "assumption": (
            "Price and quantity changes are applied independently. "
            "The scenario does not estimate how customers may respond "
            "to a price change."
        ),
    }

    if costs is not None:
        costs = costs.loc[valid_rows].astype(float)
        baseline_cost = float((costs * quantities).sum())
        scenario_cost = float(
            (
                costs
                * (1 + cost_change_percent / 100)
                * quantities
                * quantity_factor
            ).sum()
        )
        baseline_profit = baseline_revenue - baseline_cost
        scenario_profit = scenario_revenue - scenario_cost

        result.update({
            "baseline_cost": baseline_cost,
            "scenario_cost": scenario_cost,
            "cost_change": scenario_cost - baseline_cost,
            "baseline_profit": baseline_profit,
            "scenario_profit": scenario_profit,
            "profit_change": scenario_profit - baseline_profit,
        })

    return result
