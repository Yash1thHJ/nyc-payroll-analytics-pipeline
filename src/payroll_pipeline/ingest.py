"""Download NYC payroll data from the Socrata API and save it as raw Parquet."""

import logging
import time
from pathlib import Path

import pandas as pd
import requests

from payroll_pipeline import config

logger = logging.getLogger(__name__)

# The 17 columns we expect from the source, in a fixed order
RAW_COLUMNS = [
    "fiscal_year",
    "payroll_number",
    "agency_name",
    "last_name",
    "first_name",
    "mid_init",
    "agency_start_date",
    "work_location_borough",
    "title_description",
    "leave_status_as_of_june_30",
    "base_salary",
    "pay_basis",
    "regular_hours",
    "regular_gross_paid",
    "ot_hours",
    "total_ot_paid",
    "total_other_pay",
]


def fetch_page(
    fiscal_year: int, offset: int, limit: int = config.PAGE_SIZE
) -> list[dict]:
    """Fetch one page of payroll rows for a fiscal year, retrying on temporary errors."""
    params = {
        "$where": f"fiscal_year={fiscal_year}",
        "$order": ":id",
        "$limit": limit,
        "$offset": offset,
    }
    headers = (
        {"X-App-Token": config.SOCRATA_APP_TOKEN} if config.SOCRATA_APP_TOKEN else {}
    )
    for attempt in range(1, config.MAX_RETRIES + 1):
        try:
            response = requests.get(
                config.API_URL,
                headers=headers,
                params=params,
                timeout=config.REQUEST_TIMEOUT_SECONDS,
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as error:
            if attempt == config.MAX_RETRIES:
                raise
            wait_seconds = min(2**attempt, 60)
            logger.warning(
                f"FY{fiscal_year} offset {offset:,}: attempt {attempt} failed ({error}). Retrying in {wait_seconds}s"
            )
            time.sleep(wait_seconds)


def fetch_year(fiscal_year: int) -> pd.DataFrame:
    """Fetch all payroll rows for one fiscal year, page by page, as a DataFrame."""
    offset = 0
    pages = []
    while True:
        rows = fetch_page(fiscal_year, offset)
        logger.info(f"FY{fiscal_year}: fetched {len(rows):,} rows at offset {offset:,}")
        pages.append(pd.DataFrame(rows, columns=RAW_COLUMNS))
        if len(rows) < config.PAGE_SIZE:
            break
        offset += config.PAGE_SIZE  # move to next page
    return pd.concat(pages, ignore_index=True)


def save_raw(df: pd.DataFrame, fiscal_year: int) -> Path:
    """Save one fiscal year's raw data as Parquet and return the file path."""
    path = config.RAW_DIR / "payroll" / f"fiscal_year={fiscal_year}" / "data.parquet"
    path.parent.mkdir(parents=True, exist_ok=True)
    df = df.astype("string")
    df.to_parquet(path, index=False)
    logger.info(f"FY{fiscal_year}: saved {len(df):,} rows to {path}")
    return path


def ingest_year(fiscal_year: int) -> Path:
    """Download one fiscal year from the API and save it as raw Parquet."""
    df = fetch_year(fiscal_year)
    path = save_raw(df, fiscal_year)
    return path
