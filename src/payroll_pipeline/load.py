"""Load raw payroll Parquet files into the DuckDB warehouse."""

import logging

import duckdb

from payroll_pipeline import config

logger = logging.getLogger(__name__)


def load_raw() -> int:
    """Load all raw year files into the raw_payroll table and return its row count."""
    db_path = config.WAREHOUSE_DIR / "payroll.duckdb"
    db_path.parent.mkdir(parents=True, exist_ok=True)

    pattern = (config.RAW_DIR / "payroll" / "*" / "data.parquet").as_posix()

    with duckdb.connect(str(db_path)) as con:
        con.execute(
            f"create or replace table raw_payroll as "
            f"select * from read_parquet('{pattern}', hive_partitioning = false)"
        )
        row_count = con.execute("select count(*) from raw_payroll").fetchone()[0]

    logger.info(f"Loaded {row_count:,} rows into raw_payroll ({db_path})")
    return row_count
