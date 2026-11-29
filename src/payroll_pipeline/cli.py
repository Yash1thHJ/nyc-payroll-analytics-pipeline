"""Command-line entry point for the payroll pipeline."""

import argparse
import logging

from payroll_pipeline.ingest import ingest_year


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

    args = parser.parse_args()

    if args.command == "ingest":
        for year in args.year:
            ingest_year(year)
