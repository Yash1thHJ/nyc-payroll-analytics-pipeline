"""Command-line entry point for the payroll pipeline."""

import argparse
import logging

from payroll_pipeline.ingest import ingest_year
from payroll_pipeline.load import load_raw
from payroll_pipeline.validate import validate_year
from payroll_pipeline.report import build_report


def main() -> None:
    """Parse command-line arguments and run the requested pipeline step."""
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s"
    )

    parser = argparse.ArgumentParser(
        prog="payroll-pipeline", description="NYC payroll analytics pipeline"
    )
    subcommands = parser.add_subparsers(dest="command", required=True)

    ingest_parser = subcommands.add_parser(
        "ingest", help="Download fiscal years from the API as raw Parquet"
    )
    ingest_parser.add_argument(
        "--year",
        type=int,
        nargs="+",
        required=True,
        help="One or more fiscal years, e.g. 2024 2025",
    )

    validate_parser = subcommands.add_parser(
        "validate", help="Validate raw Parquet files against the schema"
    )
    validate_parser.add_argument(
        "--year", type=int, nargs="+", required=True, help="One or more fiscal years"
    )
    subcommands.add_parser("load", help="Load all raw Parquet files into DuckDB")
    subcommands.add_parser("report", help="Build the HTML report from the marts")


    args = parser.parse_args()

    if args.command == "ingest":
        for year in args.year:
            ingest_year(year)

    elif args.command == "validate":
        for year in args.year:
            validate_year(year)

    elif args.command == "load":
        load_raw()

    elif args.command == "report":
        build_report()