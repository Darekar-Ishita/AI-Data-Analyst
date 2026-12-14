
import os
import re

import streamlit as st
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from streamlit.errors import StreamlitSecretNotFoundError


load_dotenv()


def _get_api_key(variable_name):
    api_key = os.getenv(variable_name)
    if not api_key:
        try:
            api_key = st.secrets.get(variable_name)
        except StreamlitSecretNotFoundError:
            api_key = None

    return api_key


def _create_llm(api_key):
    return ChatGroq(
        model="openai/gpt-oss-120b",
        api_key=api_key,
        temperature=0,
        max_retries=2
    )


def get_llm():
    """Initialize the Groq language model for existing AI features."""

    api_key = _get_api_key("GROQ_API_KEY")
    if not api_key:
        raise ValueError(
            "Groq API key is missing. Configure GROQ_API_KEY in .env."
        )

    return _create_llm(api_key)


def get_what_if_llm():
    """Initialize the What-if explainer with its dedicated Groq key."""

    api_key = _get_api_key("GROQ_API_KEY_2")
    if not api_key:
        raise ValueError(
            "Groq API key is missing. Configure GROQ_API_KEY_2 in .env."
        )

    return _create_llm(api_key)


def generate_sql(question, schema):
    """Generate SQL from a natural-language question."""

    llm = get_llm()

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            """
            You are an expert DuckDB SQL data analyst.

            Generate one SQL query to answer the user's question.

            Rules:
            1. Use only the table named dataset.
            2. Use only columns present in the supplied schema.
            3. Generate SELECT queries only.
            4. Never generate INSERT, UPDATE, DELETE, DROP,
               ALTER, CREATE, COPY, ATTACH or DETACH.
            5. Never access external files or databases.
            6. Do not use table functions.
            7. Generate only one SQL statement.
            8. Use correct DuckDB SQL syntax.
            9. Return SQL only without Markdown or explanations.
            """
        ),
        (
            "human",
            """
            Dataset schema:
            {schema}

            User question:
            {question}
            """
        )
    ])

    response = llm.invoke(
        prompt.format_messages(
            schema=schema,
            question=question
        )
    )

    sql = response.content.strip()

    sql = re.sub(
        r"^```(?:sql)?\s*|\s*```$",
        "",
        sql,
        flags=re.IGNORECASE
    ).strip()

    return sql


def generate_insights(question, results):
    """Explain the actual query results."""

    llm = get_llm()

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            """
            You are a professional data analyst.

            Explain results in simple language.

            Rules:
            1. Use only the supplied results.
            2. Never invent numbers or observations.
            3. Explain important patterns.
            4. Distinguish observations from explanations.
            5. Suggest useful follow-up analysis.
            6. If results are empty, say so.
            """
        ),
        (
            "human",
            """
            User question:
            {question}

            Actual query results:
            {results}

            Explain the findings.
            """
        )
    ])

    response = llm.invoke(
        prompt.format_messages(
            question=question,
            results=results
        )
    )

    return response.content


def generate_what_if_explanation(scenario):
    """Explain a what-if scenario using only its supplied summary metrics."""

    llm = get_what_if_llm()

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            """
            You are a careful data analyst explaining a user-defined
            what-if scenario.

            Use only the supplied scenario values. Do not invent numbers,
            claim that the scenario is a prediction, or infer causal
            relationships that were not provided. Clearly state the
            assumptions and explain that actual outcomes may differ.
            Keep the explanation concise and understandable.
            """
        ),
        (
            "human",
            """
            Scenario summary:
            {scenario}

            Explain the baseline, the scenario result, and the difference.
            """
        )
    ])

    response = llm.invoke(
        prompt.format_messages(scenario=scenario)
    )

    return response.content
