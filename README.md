# DataPilot AI

DataPilot AI is a Streamlit dashboard for exploring CSV and Excel datasets, building visualizations, and using AI-assisted analysis.

## Features

- **Dataset dashboard:** Upload multiple CSV or XLSX files, switch between datasets, and review record counts, columns, missing values, duplicates, and data previews.
- **Combine datasets:** Append files with matching column names, or join related files by choosing the key columns and join type. Preview the result before adding it; original datasets remain available.
- **Data Explorer:** Filter and inspect records, then export filtered data as CSV or Excel.
- **AI Analyst Chat:** Ask questions about a dataset. Groq generates SQL, the app validates it, and DuckDB runs it against the uploaded data.
- **Visualizations:** Create interactive charts and download charts as HTML or a summary dashboard image as PNG.
- **Reports:** Generate and download PDF and Excel analysis reports.
- **What-if Analysis:** Adjust a numeric metric or model revenue and optional profit using selected price, quantity, and cost columns. Calculations run locally; optional AI explanations use a separate Groq key. Results are scenarios, not guaranteed forecasts.

## Working with multiple files

Upload multiple files from the Dashboard. Each file remains a separate dataset, and **Active dataset** controls which one the analysis pages use.

- To combine unrelated files with the same columns, choose **Append files with matching columns**, select the files, preview the appended rows, then add the new dataset.
- To combine related files, choose **Join related files by a key**, select the left and right datasets, choose the matching key columns and join type, then preview and add the result.
- Join types are left, inner, right, and full. Duplicate keys can produce multiple matching rows, so check the preview and row count before adding the result.

  <img width="948" height="419" alt="image" src="https://github.com/user-attachments/assets/d61b9273-9497-49e6-ba9c-41a006f71b95" />

## Application flow

```mermaid
flowchart TD
    A([Open DataPilot AI]) --> B[Upload one or more CSV/XLSX files]
    B --> C[Validate and load datasets]
    C --> D{Combine files?}
    D -->|No| E[Keep datasets separate]
    D -->|Append| F[Select files with matching columns]
    D -->|Join| G[Choose datasets, key columns, and join type]
    F --> H[Preview and add combined dataset]
    G --> H
    E --> I[Select active dataset]
    H --> I
    I --> J{Choose an analysis}
    J --> K[Dashboard and Data Explorer]
    J --> L[Visualizations and Reports]
    J --> M[AI Analyst Chat]
    M --> N[Groq generates SQL]
    N --> O[Validate read-only query]
    O --> P[Run query in DuckDB]
    P --> Q[Show results and AI explanation]
    J --> R[What-if Analysis]
    R --> S[Calculate scenario locally]
    S --> T{Request AI explanation?}
    T -->|Yes| U[Groq using GROQ_API_KEY_2]
    T -->|No| V[Show scenario results]
    U --> V

    classDef startEnd fill:#0f172a,stroke:#38bdf8,color:#f8fafc,stroke-width:2px;
    classDef input fill:#dbeafe,stroke:#2563eb,color:#1e3a8a,stroke-width:1.5px;
    classDef dataset fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e,stroke-width:1.5px;
    classDef process fill:#ede9fe,stroke:#7c3aed,color:#3b0764,stroke-width:1.5px;
    classDef decision fill:#ffedd5,stroke:#f97316,color:#7c2d12,stroke-width:2px;
    classDef analysis fill:#dcfce7,stroke:#16a34a,color:#14532d,stroke-width:1.5px;
    classDef ai fill:#fce7f3,stroke:#db2777,color:#831843,stroke-width:1.5px;
    classDef local fill:#cffafe,stroke:#0891b2,color:#164e63,stroke-width:1.5px;

    class A startEnd;
    class B input;
    class C,E,I dataset;
    class D,J,T decision;
    class F,G,H,O process;
    class K,L analysis;
    class M,N,Q,U ai;
    class P,R,S,V local;
    linkStyle default stroke:#64748b,stroke-width:1.5px;
```

## Requirements

- Python 3
- A Groq API key is optional and is only needed for Groq-powered features.

## Run locally

Clone the repository and move into the project directory:

```bash
git clone https://github.com/Darekar-Ishita/AI-Data-Analyst.git
cd AI-Data-Analyst
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS or Linux:

```bash
source .venv/bin/activate
```

Install dependencies and start the app:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed by Streamlit, usually `http://localhost:8501`.

## Configure Groq API keys

For local development, create a `.env` file in the project root:

```dotenv
GROQ_API_KEY=your_groq_api_key
GROQ_API_KEY_2=your_second_groq_api_key
```

- `GROQ_API_KEY` is used by the app's primary AI features.
- `GROQ_API_KEY_2` is reserved for What-if Analysis explanations.

Set these as environment variables in your hosting provider when deploying. Keep real keys private: `.env` is excluded by `.gitignore` and should never be committed. Dataset upload, filtering, local calculations, and charts do not require a Groq key.

## Try the sample dataset

Upload [`tests/fixtures/comprehensive_sales_test.csv`](tests/fixtures/comprehensive_sales_test.csv) from the Dashboard. It contains sales data for trying filters, charts, reports, and What-if scenarios.

The sample intentionally includes a duplicate row, missing optional values, and a quantity outlier. Revenue and profit are calculated as:

```text
Revenue = UnitPrice * Quantity
Profit = Revenue - (UnitCost * Quantity)
```

## Deploy to Render

Create a **Web Service** connected to this repository and use:

- **Build command:** `pip install -r requirements.txt`
- **Start command:** `streamlit run app.py --server.address 0.0.0.0 --server.port $PORT`

Add `GROQ_API_KEY` and, if you want What-if AI explanations, `GROQ_API_KEY_2` in the service's **Environment** settings. Free-instance limits and sleep behavior may affect availability and response times.

### Share a branded link preview

The `share/` folder contains a static page with Open Graph metadata and the DataPilot AI preview image. To deploy it, create a separate **Static Site** in Render from this repository:

- **Root directory:** leave blank
- **Build command:** leave blank
- **Publish directory:** `share`
- **Name:** `datapilot-ai-share` (if available)

The share page links to the web app above. If Render assigns a different URL, update the `og:url`, `og:image`, `og:image:secure_url`, and `twitter:image` URLs in `share/index.html` to use that exact URL, then push the change and wait for the static site to redeploy. Share the Static Site URL to show the preview card; the existing web app URL remains unchanged.

## Run tests

Install the requirements, then run:

```bash
python -m pytest -q
```

## Project structure

```text
app.py                          Main dashboard and dataset upload
pages/                          Data Explorer, AI Chat, Visualizations, Reports, What-if
src/                            Data loading, AI, DuckDB, charting, and export logic
tests/                          Automated tests and sample datasets
requirements.txt                Python dependencies
```

## Data and privacy

Uploaded datasets are processed locally by the app's Python and DuckDB components. When you use a Groq-powered feature, the app sends the prompt and relevant context needed for that request to Groq. Avoid using confidential or sensitive datasets unless your organization's policies allow it.

AI-generated SQL is restricted to read-only queries against the uploaded dataset. What-if results are calculated from the selected columns and assumptions; changing a price does not automatically predict how customer demand will respond.
