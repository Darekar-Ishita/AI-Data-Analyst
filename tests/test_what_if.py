import pytest
import pandas as pd

import src.ai_engine as ai_engine
from src.what_if import (
    calculate_metric_scenario,
    calculate_revenue_profit_scenario,
)


def test_generic_metric_scenario_uses_selected_aggregation():
    dataframe = pd.DataFrame({"Sales": [100, 200, None]})

    scenario = calculate_metric_scenario(
        dataframe,
        metric_column="Sales",
        change_percent=10,
        aggregation="sum",
    )

    assert scenario["baseline"] == pytest.approx(300)
    assert scenario["scenario"] == pytest.approx(330)
    assert scenario["rows_used"] == 2


def test_generic_metric_scenario_supports_average():
    dataframe = pd.DataFrame({"Sales": [100, 200]})

    scenario = calculate_metric_scenario(
        dataframe,
        metric_column="Sales",
        change_percent=-20,
        aggregation="mean",
    )

    assert scenario["baseline"] == pytest.approx(150)
    assert scenario["scenario"] == pytest.approx(120)


def test_generic_metric_scenario_rejects_invalid_change():
    dataframe = pd.DataFrame({"Sales": [100]})

    with pytest.raises(ValueError, match="cannot be less than -100%"):
        calculate_metric_scenario(
            dataframe,
            metric_column="Sales",
            change_percent=-101,
        )


def test_revenue_profit_scenario_calculates_selected_columns():
    dataframe = pd.DataFrame({
        "Price": [10, 20],
        "Quantity": [2, 3],
        "Unit cost": [4, 5],
    })

    scenario = calculate_revenue_profit_scenario(
        dataframe,
        price_column="Price",
        quantity_column="Quantity",
        cost_column="Unit cost",
        price_change_percent=10,
        quantity_change_percent=20,
        cost_change_percent=5,
    )

    assert scenario["baseline_revenue"] == pytest.approx(80)
    assert scenario["scenario_revenue"] == pytest.approx(105.6)
    assert scenario["baseline_profit"] == pytest.approx(57)
    assert scenario["scenario_profit"] == pytest.approx(76.62)


def test_revenue_scenario_defaults_to_one_unit_per_row():
    dataframe = pd.DataFrame({"Price": [10, 20]})

    scenario = calculate_revenue_profit_scenario(
        dataframe,
        price_column="Price",
        price_change_percent=10,
    )

    assert scenario["baseline_revenue"] == pytest.approx(30)
    assert scenario["scenario_revenue"] == pytest.approx(33)
    assert "baseline_profit" not in scenario


def test_what_if_llm_uses_its_dedicated_api_key(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "existing-work-key")
    monkeypatch.setenv("GROQ_API_KEY_2", "what-if-work-key")
    llm_arguments = {}
    expected_llm = object()

    def create_llm(**arguments):
        llm_arguments.update(arguments)
        return expected_llm

    monkeypatch.setattr(ai_engine, "ChatGroq", create_llm)

    assert ai_engine.get_what_if_llm() is expected_llm
    assert llm_arguments["api_key"] == "what-if-work-key"


def test_what_if_llm_does_not_fall_back_to_other_work_key(
    monkeypatch,
):
    monkeypatch.delenv("GROQ_API_KEY_2", raising=False)
    monkeypatch.setenv("GROQ_API_KEY", "existing-work-key")

    with pytest.raises(ValueError, match="GROQ_API_KEY_2"):
        ai_engine.get_what_if_llm()
