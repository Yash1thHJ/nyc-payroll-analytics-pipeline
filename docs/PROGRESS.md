# Progress Log

> Update this file at the end of every work session.
> AI assistants: read this right after `CLAUDE.md`.

## Current status
- **Current day / sprint:** Day 7 — automated HTML report
- **Last updated:** 2026-12-04

## Session log

### 2026-11-19
- **Done:** Planned the project; agreed on dataset, stack, rules (`CLAUDE.md`).
- **Next:** Create the repo, set up uv, build the folder structure, explore the API by hand, write `docs/data_profile.md`.
- **Blockers / questions:** —
- **New concepts learned:** —

### 2026-11-19 (session 2)
- **Done:** Set up repo, uv environment, folder structure, rules files. First PR reviewed and merged.
- **Next:** Part B: app token, explore data with SoQL, write docs/data_profile.md.
- **Blockers / questions:** —
- **New concepts learned:** PATH, uv, virtual environment, pyproject.toml, uv.lock, src layout, .gitignore/.gitkeep, Markdown, PR review, local vs remote.

### 2026-11-20
- **Done:** Got API app token (stored in .env). Profiled the source with SoQL: row counts, grain, pay basis, leave status, negative pay, missing boroughs. Wrote docs/data_profile.md.
- **Next:** Day 2: ingest.py, API → raw Parquet by fiscal year (pagination, logging, retries, idempotent).
- **Blockers / questions:** —
- **New concepts learned:** data profiling, grain, SoQL, reconciliation, share vs rate, systematic vs random missingness, PII hashing.

### 2026-11-23 to 2026-11-29
- **Done:** Relearned ingestion step by step in scratch/, then rebuilt ingest.py with pandas (fetch_page, fetch_year, save_raw, ingest_year). Added logging, HTTP error checks, retries with exponential backoff, and a CLI (`uv run payroll-pipeline ingest --year 2025`). FY2025 reconciles: 550,219 rows. Logging caught a silent partial download (300,000 rows), which led to the fail-loudly fix.
- **Next:** Day 3: validate raw data with pandera, load into DuckDB.
- **Blockers / questions:** —
- **New concepts learned:** requests, JSON → Python objects, pagination/offset, functions + type hints, Parquet, logging, silent failures, try/except, retries/backoff, argparse CLI.

### 2026-11-30 to 2026-12-02
- **Done:** Raw validation with pandera (17-column schema, strict, lazy) in validate.py; DuckDB load (all raw files → raw_payroll, idempotent) in load.py; validate and load CLI commands. FY2025: 550,219 rows validated and loaded. Set up notebook exploration (ipykernel).
- **Next:** Day 4: dbt setup and staging models.
- **Blockers / questions:** —
- **New concepts learned:** data validation, pandera schemas, regex basics, DuckDB, SQL on Parquet, context managers.

### 2026-12-02 to 2026-12-03
- **Done:** Set up dbt (dbt-core + dbt-duckdb, profiles in repo), declared raw_payroll source, built stg_payroll (casts, text cleaning, UNKNOWN labels, person_key hash, names dropped, total_pay, negative-pay flag). FY2025: 550,219 rows, 547,371 distinct people.
- **Next:** Day 5: mart models (overtime by agency/year, headcount, pay basis).
- **Blockers / questions:** —
- **New concepts learned:** dbt project/profile/source/model, Jinja source(), views, CTEs in dbt, md5 hashing, DuckDB single-writer lock.

### 2026-12-04
- **Done:** Built mart_agency_year and mart_pay_basis_year (tables). Ingested FY2022–2024 (FY2026 retrying); validation caught blank job titles in FY2022 → schema + staging updated. Loaded 2,279,063 rows across 4 years. Raised API timeout/retries after 503s and timeouts. First trend: NYPD overtime per employee +37% FY2022→FY2025.
- **Next:** Day 6: dbt tests (not_null, unique, accepted_values, reconciliation) and metric definitions.
- **Blockers / questions:** Why did NYPD headcount jump in FY2024? Investigate before reporting.
- **New concepts learned:** marts vs staging, ref(), table vs view materialization, parallel dbt builds, non-additive distinct counts.

### 2026-12-04 (session 2)
- **Done:** Added 11 dbt tests: not_null and accepted_values on stg_payroll; singular tests for raw→staging row count, mart pay records = staging rows, mart uniqueness; negative-pay share warning. `dbt build` passes 14/14. Wrote docs/metrics.md.
- **Next:** Day 7: automated HTML report with charts from the marts. FY2026 ingest still pending.
- **Blockers / questions:** NYPD FY2024 headcount jump still to investigate.
- **New concepts learned:** generic vs singular dbt tests, test severity (warn), dbt build, metric definitions, non-additive metrics.

### 2026-12-06
- **Done:** Ingested FY2026 (561,580 rows; retries rescued ~10 failed requests). Validation caught agency_name stored as a number: FY2026 has no agency names. Fixed ingestion to always store text; added agency lookup in staging (latest name per payroll_number), unifying the 858 rename. 5 years, 2,840,643 rows; dbt build 14/14.
- **Next:** Day 7: automated HTML report.
- **Blockers / questions:** NYPD FY2024 headcount jump still to investigate.
- **New concepts learned:** inferring missing values from a reliable key, arg_max, left joins in dbt, table aliases, notebook connection scope.

### 2026-12-07
- Built `report.py` + `payroll-pipeline report` command → `reports/index.html`
- KPI tiles (total pay, people paid, top OT agency) + 4 charts (Q1–Q4) + data notes
- Finding: Correction OT per employee $33.5k → $43.1k (FY2025→26) driven by headcount −23%, total OT flat
- Open questions: headcount swings (NYPD FY2024, Correction FY2025); per-day drop FY2022→23
- Next: Claude API summary with number-verification guardrail
- Added rule-based summary (summarize.py) + first pytest suite (4 tests, fake data)

### 2026-12-08
- CI workflow (ruff + pytest) green on PRs
- Scheduled pipeline + GitHub Pages: live report at https://yash1thhj.github.io/nyc-payroll-analytics-pipeline/
- First run failed on API 503s → retries 8, backoff capped at 60s → second run succeeded (build ~39 min)
- Parking lot: cache FY2022–2025 raw data in Actions to cut run time and API load

<!-- Copy this block for each new session:
### YYYY-MM-DD
- **Done:**
- **Next:**
- **Blockers / questions:**
- **New concepts learned:**
-->

## Parking Lot (ideas for after the MVP — do not build now)
- Docker image for the full pipeline
- Streamlit or Power BI dashboard on top of the marts
- Natural-language Q&A over the marts using the Claude API
- Fix the Olist repo (UTF-16 requirements.txt, leaked local paths, rename the repo)
