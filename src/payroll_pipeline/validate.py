"""Validate raw payroll data against the expected schema."""

import logging

import pandas as pd
import pandera.pandas as pa

from payroll_pipeline import config

logger = logging.getLogger(__name__)

NUMBER_PATTERN = r"^-?\d+(\.\d+)?$"

RAW_SCHEMA = pa.DataFrameSchema(
    {
        "fiscal_year": pa.Column(str, pa.Check.str_matches(r"^\d{4}$")),
        "payroll_number": pa.Column(str),
        "title_description": pa.Column(str, nullable=True),
        "agency_name": pa.Column(str, nullable=True),
        "work_location_borough": pa.Column(str, nullable=True),
        "agency_start_date": pa.Column(str, nullable=True),
        "last_name": pa.Column(str, nullable=True),
        "first_name": pa.Column(str, nullable=True),
        "mid_init": pa.Column(str, nullable=True),
        "pay_basis": pa.Column(
            str, pa.Check.isin(["per Annum", "per Day", "per Hour", "Prorated Annual"])
        ),
        "leave_status_as_of_june_30": pa.Column(
            str,
            pa.Check.isin(
                ["ACTIVE", "CEASED", "ON LEAVE", "ON SEPARATION LEAVE", "SEASONAL"]
            ),
        ),
        "base_salary": pa.Column(str, pa.Check.str_matches(NUMBER_PATTERN)),
        "regular_hours": pa.Column(str, pa.Check.str_matches(NUMBER_PATTERN)),
        "regular_gross_paid": pa.Column(str, pa.Check.str_matches(NUMBER_PATTERN)),
        "ot_hours": pa.Column(str, pa.Check.str_matches(NUMBER_PATTERN)),
        "total_ot_paid": pa.Column(str, pa.Check.str_matches(NUMBER_PATTERN)),
        "total_other_pay": pa.Column(str, pa.Check.str_matches(NUMBER_PATTERN)),
    },
    strict=True,
)


def validate_year(fiscal_year: int) -> None:
    """Validate one fiscal year's raw Parquet file against RAW_SCHEMA."""
    path = config.RAW_DIR / "payroll" / f"fiscal_year={fiscal_year}" / "data.parquet"
    df = pd.read_parquet(path)
    RAW_SCHEMA.validate(df, lazy=True)
    logger.info(f"FY{fiscal_year}: validated {len(df):,} rows")
