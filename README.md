# NYC Payroll Analytics Pipeline

[![CI](https://github.com/Yash1thHJ/nyc-payroll-analytics-pipeline/actions/workflows/ci.yml/badge.svg)](https://github.com/Yash1thHJ/nyc-payroll-analytics-pipeline/actions/workflows/ci.yml)
[![Pipeline](https://github.com/Yash1thHJ/nyc-payroll-analytics-pipeline/actions/workflows/pipeline.yml/badge.svg)](https://github.com/Yash1thHJ/nyc-payroll-analytics-pipeline/actions/workflows/pipeline.yml)

An automated ELT pipeline that pulls 5 fiscal years (FY2022–FY2026, ~2.8M records) of NYC Citywide Payroll data from the NYC Open Data API, validates it, models it with dbt, and publishes a tested HTML report every week.

**📊 Live report:** https://yash1thhj.github.io/nyc-payroll-analytics-pipeline/

> Portfolio project built to practise production-style data engineering and analytics.

---

## Key findings (FY2026)

- **Police drives overtime:** the NYPD paid $1.05B in overtime, about 35% of the city's $3.02B total.
- **Correction's rise is a staffing story:** overtime per employee rose 28% to $43,065, but total overtime was flat. Headcount fell 23%, so fewer people shared the same overtime.
- **Pay basis matters:** salaried (per annum) staff received $97,553 on average, while hourly workers received $12,861, mostly reflecting part-time and seasonal roles, not pay rates.

---

## Architecture

```mermaid
flowchart LR
    A[NYC Open Data API] -->|requests + retries| B[Raw Parquet<br/>partitioned by year]
    B -->|pandera schema checks| C[(DuckDB)]
    C -->|dbt staging + marts + tests| D[Analytics marts]
    D -->|plotly + rule-based summary| E[HTML report]
    E -->|GitHub Actions| F[GitHub Pages]
```

| Stage | What it does | Tools |
|---|---|---|
| Ingest | Pages through the API, retries with capped backoff, saves raw text to Parquet | requests, pandas, pyarrow |
| Validate | Checks every column's format and allowed values; fails loudly | pandera |
| Load | Loads all raw files into a warehouse table (idempotent) | DuckDB |
| Transform | Cleans types, hashes names into a person key, builds agency and pay-basis marts | dbt |
| Test | Not-null, accepted values, row-count reconciliation, uniqueness | dbt tests, pytest |
| Report | KPI tiles, 4 interactive charts, a summary and data caveats | plotly |
| Automate | Lint + tests on every PR; full pipeline weekly; deploys the report | GitHub Actions, Pages |

---

## Data quality and privacy

- Raw data is stored as text and only typed in dbt, so nothing is silently lost on load
- Employee names are never shown: they're hashed into a `person_key` and dropped from all outputs
- Known data issues are documented in [`docs/data_profile.md`](docs/data_profile.md) (e.g. FY2026 has no agency names, so they're inferred from the payroll number)
- Metric definitions and caveats: [`docs/metrics.md`](docs/metrics.md)

---

## Run it locally

Requires Python 3.12 and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/Yash1thHJ/nyc-payroll-analytics-pipeline.git
cd nyc-payroll-analytics-pipeline
uv sync

# optional: a free Socrata app token for higher rate limits
echo "SOCRATA_APP_TOKEN=your-token" > .env

uv run payroll-pipeline ingest --year 2022 2023 2024 2025 2026
uv run payroll-pipeline validate --year 2022 2023 2024 2025 2026
uv run payroll-pipeline load
uv run dbt build --project-dir dbt --profiles-dir dbt
uv run payroll-pipeline report   # → reports/index.html
```

Run the tests: `uv run pytest`

---

## Project structure

```
src/payroll_pipeline/   ingest, validate, load, report, summarize, CLI
dbt/                    staging + mart models and tests
tests/                  pytest unit tests
docs/                   data profile, metrics, glossary, progress log
.github/workflows/      CI and scheduled pipeline
```

---

## Data source

[NYC Citywide Payroll Data](https://data.cityofnewyork.us/City-Government/Citywide-Payroll-Data-Fiscal-Year-/k397-673e) (NYC Open Data, dataset `k397-673e`).

## License

MIT