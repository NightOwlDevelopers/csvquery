import argparse
from .config import VERSION, DESCRIPTION, SELECT_HELP

_AGG_CHOICES = ["sum", "avg", "count", "min", "max"]
_FORMAT_CHOICES = ["csv", "json", "table"]


def get_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="csvquery", description=DESCRIPTION)
    parser.add_argument("--version", action="version", version=VERSION)

    subparsers = parser.add_subparsers(dest="command", help="Subcommands")

    select_parser = subparsers.add_parser("select", help=SELECT_HELP)
    select_parser.add_argument("--csv", required=True, help="Path to CSV file")
    select_parser.add_argument("--columns", required=True, help="Comma-separated columns to project")
    select_parser.add_argument("--where", help="Filter criteria (format: key=value)")
    select_parser.add_argument(
        "--agg",
        choices=_AGG_CHOICES,
        help="Aggregation function to apply",
    )
    select_parser.add_argument("--agg-column", help="Column to aggregate on")
    select_parser.add_argument(
        "--format",
        choices=_FORMAT_CHOICES,
        default="csv",
        help="Output format (default: csv)",
    )
    select_parser.add_argument(
        "--order-by",
        help="ORDER BY spec, e.g. 'col1 asc,col2 desc'",
    )
    select_parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Maximum number of output rows",
    )
    select_parser.add_argument(
        "--offset",
        type=int,
        default=None,
        help="Number of rows to skip before output",
    )
    select_parser.add_argument(
        "--distinct",
        action="store_true",
        default=False,
        help="Remove duplicate rows from the result",
    )

    schema_parser = subparsers.add_parser("schema", help="Print inferred schema of a CSV file")
    schema_parser.add_argument("--csv", required=True, help="Path to CSV file")
    schema_parser.add_argument(
        "--format",
        choices=["table", "json"],
        default="table",
        help="Output format for schema (default: table)",
    )

    return parser
