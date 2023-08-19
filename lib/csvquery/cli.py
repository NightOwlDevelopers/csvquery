import sys
from .errors import CsvQueryError, QueryExecutionError
from .engine import query_csv, schema_csv
from .cli_parser import get_parser


def main():
    parser = get_parser()
    if len(sys.argv) == 1:
        parser.print_usage(sys.stderr)
        sys.exit(2)

    parsed_args = parser.parse_args()

    if not parsed_args.command:
        parser.print_usage(sys.stderr)
        sys.exit(2)

    try:
        if parsed_args.command == "schema":
            result = schema_csv(
                csv_path=parsed_args.csv,
                output_format=parsed_args.format,
            )
            print(result)
            sys.exit(0)

        if parsed_args.command == "select":
            columns_list = [c.strip() for c in parsed_args.columns.split(',') if c.strip()]
            if not columns_list:
                raise QueryExecutionError("At least one column must be specified in --columns")

            result = query_csv(
                csv_path=parsed_args.csv,
                columns_list=columns_list,
                where_clause=parsed_args.where,
                agg=parsed_args.agg,
                agg_column=parsed_args.agg_column,
                output_format=getattr(parsed_args, 'format', 'csv'),
                order_by=getattr(parsed_args, 'order_by', None),
                limit=getattr(parsed_args, 'limit', None),
                offset=getattr(parsed_args, 'offset', None),
                distinct=getattr(parsed_args, 'distinct', False),
            )
            print(result)
            sys.exit(0)

    except CsvQueryError as e:
        sys.stderr.write(f"csvquery: error: {e}\n")
        sys.exit(1)
    except Exception as e:
        sys.stderr.write(f"csvquery: error: {e}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
