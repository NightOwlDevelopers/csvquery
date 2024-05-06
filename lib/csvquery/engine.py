import json
from typing import Optional, List, Tuple
from .reader import load_and_parse_csv
from .filter import apply_where, apply_distinct, apply_order_by, apply_limit_offset, parse_order_spec
from .agg import apply_aggregation
from .writer import project_columns, format_as_json, format_as_table
from .schema import infer_schema


def query_csv(
    csv_path: str,
    columns_list: list,
    where_clause: str = None,
    agg: str = None,
    agg_column: str = None,
    output_format: str = "csv",
    order_by: str = None,
    limit: Optional[int] = None,
    offset: Optional[int] = None,
    distinct: bool = False,
) -> str:
    rows = load_and_parse_csv(csv_path)

    headers = rows[0]
    data_rows = rows[1:]

    filtered_rows = apply_where(headers, data_rows, where_clause)

    if distinct:
        filtered_rows = apply_distinct(headers, filtered_rows)

    if order_by:
        order_specs = parse_order_spec(order_by)
        filtered_rows = apply_order_by(headers, filtered_rows, order_specs)

    if limit is not None or offset is not None:
        filtered_rows = apply_limit_offset(filtered_rows, limit, offset)

    if agg:
        return apply_aggregation(headers, filtered_rows, agg, agg_column)

    if output_format == "json":
        return format_as_json(headers, filtered_rows, columns_list)
    if output_format == "table":
        return format_as_table(headers, filtered_rows, columns_list)
    return project_columns(headers, filtered_rows, columns_list)


def schema_csv(csv_path: str, output_format: str = "table") -> str:
    """Load a CSV file and return its inferred schema as a formatted string."""
    rows = load_and_parse_csv(csv_path)
    schema = infer_schema(rows)
    if output_format == "json":
        return json.dumps(schema.to_dict(), indent=2)
    return schema.format_table()
