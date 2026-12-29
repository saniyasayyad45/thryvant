# THRYVANT — AI-Powered E-commerce Analytics & Insights Assistant

[🚀 **Live Demo**](https://thryvant.streamlit.app)

**Understand your data. Move business forward.**

THRYVANT is an e-commerce analytics and AI-assisted business intelligence platform that transforms transactional data into actionable business insights.

Built with Python, PostgreSQL and Streamlit, it combines interactive analytics dashboards with a controlled natural-language-to-SQL workflow, allowing users to explore business performance and inspect the SQL behind their results.

## Project Overview

E-commerce businesses generate data across orders, customers, products, payments and deliveries. Turning this data into reliable business insights requires data preparation, analytical modelling and well-defined business metrics.

THRYVANT brings these capabilities together in one application.

Users can:

- Monitor revenue and business performance.
- Analyse customer purchasing behaviour.
- Explore product category performance.
- Evaluate delivery operations.
- Ask business questions in natural language and inspect the SQL behind the answers.

## Key Features

### 1. Business Intelligence Dashboard

- Delivered item revenue and average order value.
- Customer and repeat-purchase metrics.
- Revenue trends and month-over-month analysis.
- Delivery performance indicators.

### 2. Revenue Analytics

- Monthly revenue trends.
- Delivered order analysis.
- Revenue performance over time.

### 3. Customer Analytics

- Unique customer analysis.
- One-time versus repeat customers.
- Repeat customer rate.

### 4. Category Analytics

- Revenue by product category.
- Items sold by category.
- Top-performing categories.

### 5. Delivery Analytics

- On-time versus late deliveries.
- Average delivery duration.
- Monthly delivery performance.
- Identification of weaker delivery periods.

## Application Preview

### Business Overview
![THRYVANT Business Overview](docs/screenshots/business-overview.png)

### Revenue Analytics
![THRYVANT Revenue Analytics](docs/screenshots/revenue-analytics.png)

### Customer Analytics
![THRYVANT Customer Analytics](docs/screenshots/customer-analytics.png)

### Category Analytics
![THRYVANT Category Analytics](docs/screenshots/category-analytics.png)

### Delivery Analytics
![THRYVANT Delivery Analytics](docs/screenshots/delivery-analytics.png)

### Ask THRYVANT
![THRYVANT AI Assistant](docs/screenshots/ask-thryvant.png)

### 6. Ask THRYVANT — Natural Language to SQL

Users can ask business questions such as:

- Which are the top five product categories by revenue?
- What is our repeat customer rate?
- What is our overall on-time delivery rate?
- Which category sold the most items?
- What was the revenue in January 2018?

The query workflow:

1. Normalises the user's question.
2. Checks for a matching verified SQL template.
3. Uses Ollama as a local LLM fallback when enabled.
4. Applies business-rule validation and SQL validation.
5. Executes validated queries against PostgreSQL.
6. Displays query results and the generated SQL.

The public deployment runs in template-only mode. Unsupported questions are returned as unsupported rather than sent to an unavailable local model.

## Technology Stack

| Area | Technologies |
|---|---|
| Programming | Python |
| Database | PostgreSQL, Neon |
| Query Language | SQL |
| Dashboard | Streamlit |
| Visualisation | Plotly |
| Data Processing | Pandas, NumPy |
| AI Integration | Ollama, Qwen 2.5 |
| SQL Validation | SQLGlot |
| Database Connectivity | SQLAlchemy, psycopg2 |
| Testing | Pytest |
| Version Control | Git, GitHub |

## Deployment & AI Execution Modes

THRYVANT supports two execution modes:

| Mode | Configuration | Behaviour |
|---|---|---|
| Local Development | Ollama + Qwen 2.5 | Uses verified SQL templates with a local LLM fallback for query generation. |
| Public Deployment | Streamlit Community Cloud + Neon PostgreSQL | Uses verified SQL templates to process supported natural-language questions. |

### Public Demo Architecture

- **Frontend:** Streamlit Community Cloud
- **Database:** Neon PostgreSQL
- **Query Handling:** Verified SQL templates
- **SQL Validation:** SQLGlot and application-level business rules

The public deployment runs in template-only mode because the local Ollama service is not hosted with the application.

This allows the public demo to execute supported, verified queries without depending on a locally hosted language model.

## How Ask THRYVANT Works

The natural-language query workflow follows these steps:

1. **User Input:** The user submits a business question.
2. **Question Processing:** The application normalises the question and identifies relevant business metrics and date filters.
3. **Query Selection:** The system matches the question against verified SQL templates. Local mode can use Ollama as a fallback.
4. **Business Validation:** Application-level rules check whether the SQL follows the intended business metric definitions.
5. **SQL Validation:** SQLGlot checks the query structure, approved views and allowed columns.
6. **Query Execution:** Validated SQL is executed against PostgreSQL using SQLAlchemy.
7. **Results:** The application displays the resulting data and generated SQL.

This workflow combines natural-language interaction with controlled, schema-aware SQL execution.

## Dataset

**Olist Brazilian E-Commerce Public Dataset**

Source: [Kaggle — Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

The project uses historical Brazilian e-commerce data covering 2016–2018.

### Dataset Characteristics

- 9 CSV files.
- Approximately 1.65 million records across the source files.
- Customer, order, product, seller, payment, review and delivery information.

The geolocation file is not required for the current analytics views.

**Important:** This dataset represents historical Brazilian e-commerce activity. Results should not be interpreted as current market performance or Indian e-commerce benchmarks.

## Selected Business Findings

| Metric | Result |
|---|---:|
| Delivered item revenue | R$13,221,498.11 |
| Delivered orders | 96,478 |
| Average order value | R$137.04 |
| Unique customers with delivered orders | 93,358 |
| Repeat customer rate | 3.00% |
| Eligible delivery orders | 96,446 |
| On-time delivery rate | 91.89% |

### Additional Findings

- The top 10 product categories account for 62.43% of delivered item revenue.
- The top three categories account for 25.89%.
- March 2018 had an on-time delivery rate of 78.64% across 7,003 eligible orders.

### Business Metric Definitions

- **Delivered item revenue:** Sum of item prices for delivered orders, excluding freight.
- **Average order value:** Delivered item revenue divided by delivered orders.
- **Repeat customer rate:** Percentage of unique customers with more than one delivered order during the observed period.
- **On-time delivery rate:** Percentage of eligible delivered orders received on or before their estimated delivery date.

Delivery metrics exclude orders with missing or invalid timestamps and chronology inconsistencies where applicable.

## Project Architecture

```text
THRYVANT/
│
├── app/
│   ├── main.py
│   └── pages/
│       ├── 1_Revenue_Analytics.py
│       ├── 2_Customer_Analytics.py
│       ├── 3_Category_Analytics.py
│       ├── 4_Delivery_Analytics.py
│       └── 5_Ask_THRYVANT.py
│
├── src/
│   ├── ai/
│   │   ├── assistant.py
│   │   ├── sql_generator.py
│   │   ├── sql_validator.py
│   │   ├── sql_executor.py
│   │   ├── query_templates.py
│   │   └── prompts.py
│   │
│   ├── analytics/
│   ├── database/
│   └── data/
│
├── sql/
│   ├── 01_create_raw_tables.sql
│   ├── 02_data_quality_checks.sql
│   ├── 03_delivery_quality_checks.sql
│   ├── 04_business_kpis.sql
│   ├── 05_customer_analytics.sql
│   ├── 06_category_analytics.sql
│   ├── 07_delivery_analytics.sql
│   ├── 08_create_analytics_views.sql
│   └── 09_customer_revenue.sql
│
├── tests/
│   └── test_sql_generator.py
│
├── docs/
├── data/
├── requirements.txt
├── .env.example
└── README.md
```

## Setup and Installation

### Prerequisites

- Python 3.13
- PostgreSQL
- Git
- Ollama (optional, for local LLM fallback)

### 1. Clone the Repository

```bash
git clone https://github.com/saniyasayyad45/thryvant.git
cd thryvant
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file using `.env.example` as a reference.

Configure your PostgreSQL connection and local model settings:

```dotenv
DATABASE_URL=postgresql+psycopg2://USER:PASSWORD@HOST:PORT/DATABASE
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:1.5b
THRYVANT_TEMPLATE_ONLY=false
```

Never commit your actual `.env` file or database credentials.

### 5. Prepare the Database

Download the Olist dataset from Kaggle and place the required CSV files in:

```text
data/raw/archive/
```

Create the raw database tables and run the SQL scripts in the `sql/` directory to prepare the analytics views.

### 6. Run the Application

```bash
streamlit run app/main.py
```

## Testing

Run the automated tests:

```bash
THRYVANT_TEMPLATE_ONLY=true python -m pytest -v
```

### Current Automated Test Coverage

The initial automated test suite covers:

- Empty question validation.
- Verified SQL template selection.
- Blocking Ollama fallback in template-only mode.

## Current Limitations

- The dataset covers historical Brazilian e-commerce transactions from 2016–2018.
- Natural-language question coverage depends on the available verified SQL templates.
- Local Ollama fallback requires an accessible Ollama service.
- The public template-only mode does not support arbitrary natural-language questions.
- The dataset does not contain the cost and marketing-spend information required for profitability analysis.

## Future Improvements

- Expand verified natural-language query coverage.
- Add automated tests for SQL validation and execution.
- Introduce evaluation metrics for natural-language query accuracy.
- Explore hosted LLM inference for broader natural-language question support.

## Data Attribution

This project uses the Olist Brazilian E-Commerce Public Dataset from Kaggle.

Please refer to the dataset's stated **CC BY-NC-SA 4.0** licence and its attribution, non-commercial and share-alike requirements.

---

**THRYVANT**  
*Understand your data. Move business forward.*