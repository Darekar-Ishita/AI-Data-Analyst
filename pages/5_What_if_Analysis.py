import json

import pandas as pd
import streamlit as st
from groq import GroqError

from src.ai_engine import generate_what_if_explanation
from src.ui import apply_global_styles, render_sidebar
from src.what_if import (
    calculate_metric_scenario,
    calculate_revenue_profit_scenario,
)


st.set_page_config(
    page_title="What-if Analysis | DataPilot AI",
    page_icon="assets/datapilot-icon.png",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_global_styles()
render_sidebar()

st.markdown(
    '<div class="page-heading">🧪 What-if Analysis</div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="page-description">'
    'Explore user-defined scenarios and compare them with your data baseline.'
    '</div>',
    unsafe_allow_html=True,
)

dataframe = st.session_state.get("dataframe")
if not isinstance(dataframe, pd.DataFrame):
    st.warning("No dataset is currently loaded.")
    st.info("Upload a CSV or Excel file from the Dashboard first.")
    st.page_link("app.py", label="Go to Dashboard", icon="🏠")
    st.stop()

if dataframe.empty:
    st.warning("The uploaded dataset contains no records.")
    st.stop()

numeric_columns = dataframe.select_dtypes(include="number").columns.tolist()
if not numeric_columns:
    st.warning("This dataset has no numeric columns for scenario analysis.")
    st.stop()

st.info(
    "Scenarios are calculations based on the assumptions you choose; "
    "they are not forecasts or guarantees."
)


def render_ai_explanation(mode, scenario):
    signature = json.dumps(scenario, sort_keys=True)
    signature_key = f"what_if_{mode}_signature"
    explanation_key = f"what_if_{mode}_explanation"

    if st.session_state.get(signature_key) != signature:
        st.session_state[signature_key] = signature
        st.session_state[explanation_key] = None

    if st.button(
        "Explain this scenario with AI",
        key=f"what_if_{mode}_explain_button",
    ):
        try:
            with st.spinner("Generating explanation..."):
                st.session_state[explanation_key] = (
                    generate_what_if_explanation(signature)
                )
        except ValueError as error:
            st.error(str(error))
        except GroqError as error:
            st.error("Groq could not generate the explanation.")
            st.caption(str(error))

    explanation = st.session_state.get(explanation_key)
    if explanation:
        st.markdown("#### AI explanation")
        st.write(explanation)


generic_tab, business_tab = st.tabs([
    "Generic metric",
    "Revenue and profit",
])

with generic_tab:
    st.markdown("### Adjust a numeric metric")
    metric_column = st.selectbox(
        "Metric column",
        numeric_columns,
        key="what_if_metric_column",
    )
    aggregation = st.radio(
        "Compare using",
        ["sum", "mean"],
        format_func=lambda value: "Total (sum)" if value == "sum" else "Average",
        horizontal=True,
        key="what_if_metric_aggregation",
    )
    metric_change = st.slider(
        "Assumed change (%)",
        min_value=-100,
        max_value=200,
        value=10,
        key="what_if_metric_change",
    )

    try:
        metric_scenario = calculate_metric_scenario(
            dataframe,
            metric_column,
            metric_change,
            aggregation,
        )
    except ValueError as error:
        st.error(str(error))
    else:
        metric_columns = st.columns(3)
        metric_columns[0].metric(
            f"Baseline {aggregation}",
            f"{metric_scenario['baseline']:,.2f}",
        )
        metric_columns[1].metric(
            "Scenario",
            f"{metric_scenario['scenario']:,.2f}",
        )
        metric_columns[2].metric(
            "Difference",
            f"{metric_scenario['change']:+,.2f}",
        )
        st.caption(
            f"Used {metric_scenario['rows_used']:,} of "
            f"{metric_scenario['total_rows']:,} rows. "
            f"{metric_scenario['assumption']}"
        )
        render_ai_explanation("metric", metric_scenario)

with business_tab:
    st.markdown("### Model revenue and optional profit")
    st.caption(
        "Choose the columns that represent unit price, quantity, and "
        "optional unit cost. Without a quantity column, each row counts "
        "as one unit."
    )

    business_columns = st.columns(3)
    price_column = business_columns[0].selectbox(
        "Price column",
        numeric_columns,
        key="what_if_price_column",
    )
    quantity_choice = business_columns[1].selectbox(
        "Quantity column",
        ["One unit per row"] + numeric_columns,
        key="what_if_quantity_column",
    )
    cost_choice = business_columns[2].selectbox(
        "Unit cost column (optional)",
        ["No cost column"] + numeric_columns,
        key="what_if_cost_column",
    )

    quantity_column = (
        None if quantity_choice == "One unit per row"
        else quantity_choice
    )
    cost_column = (
        None if cost_choice == "No cost column"
        else cost_choice
    )

    change_columns = st.columns(3)
    price_change = change_columns[0].slider(
        "Price change (%)",
        min_value=-100,
        max_value=200,
        value=0,
        key="what_if_price_change",
    )
    quantity_change = change_columns[1].slider(
        "Quantity change (%)",
        min_value=-100,
        max_value=200,
        value=0,
        key="what_if_quantity_change",
    )
    cost_change = change_columns[2].slider(
        "Unit cost change (%)",
        min_value=-100,
        max_value=200,
        value=0,
        disabled=cost_column is None,
        key="what_if_cost_change",
    )

    try:
        business_scenario = calculate_revenue_profit_scenario(
            dataframe,
            price_column=price_column,
            quantity_column=quantity_column,
            cost_column=cost_column,
            price_change_percent=price_change,
            quantity_change_percent=quantity_change,
            cost_change_percent=cost_change,
        )
    except ValueError as error:
        st.error(str(error))
    else:
        revenue_metrics = st.columns(
            3 if cost_column is not None else 2
        )
        revenue_metrics[0].metric(
            "Baseline revenue",
            f"{business_scenario['baseline_revenue']:,.2f}",
        )
        revenue_metrics[1].metric(
            "Scenario revenue",
            f"{business_scenario['scenario_revenue']:,.2f}",
        )

        if cost_column is not None:
            revenue_metrics[2].metric(
                "Scenario profit",
                f"{business_scenario['scenario_profit']:,.2f}",
                f"{business_scenario['profit_change']:+,.2f}",
            )
            st.caption(
                f"Baseline profit: "
                f"{business_scenario['baseline_profit']:,.2f}"
            )

        st.caption(
            f"Used {business_scenario['rows_used']:,} of "
            f"{business_scenario['total_rows']:,} rows. "
            f"{business_scenario['assumption']}"
        )
        render_ai_explanation("business", business_scenario)
