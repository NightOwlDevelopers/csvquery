import io
import csv
import json
from .errors import QueryExecutionError


def project_columns(headers: list, filtered_rows: list, columns_list: list) -> str:
    for col in columns_list:
        if col not in headers:
            raise QueryExecutionError(f"Column not found: {col}")

    out = io.StringIO()
    writer = csv.writer(out, lineterminator='\n')

    writer.writerow(columns_list)

    col_indices = [headers.index(c) for c in columns_list]
    for row in filtered_rows:
        projected = []
        for idx in col_indices:
            if idx < len(row):
                projected.append(row[idx])
            else:
                projected.append('')
        writer.writerow(projected)

    return out.getvalue().strip()


def format_as_json(headers: list, filtered_rows: list, columns_list: list) -> str:
    """Render the query result as a JSON array of objects."""
    for col in columns_list:
        if col not in headers:
            raise QueryExecutionError(f"Column not found: {col}")

    col_indices = [headers.index(c) for c in columns_list]
    records = []
    for row in filtered_rows:
        record = {}
        for col, idx in zip(columns_list, col_indices):
            record[col] = row[idx] if idx < len(row) else ''
        records.append(record)
    return json.dumps(records, indent=2)


def format_as_table(headers: list, filtered_rows: list, columns_list: list) -> str:
    """Render the query result as a plain-text aligned table."""
    for col in columns_list:
        if col not in headers:
            raise QueryExecutionError(f"Column not found: {col}")

    col_indices = [headers.index(c) for c in columns_list]
    projected_rows = []
    for row in filtered_rows:
        projected_rows.append([row[idx] if idx < len(row) else '' for idx in col_indices])

    widths = [len(col) for col in columns_list]
    for row in projected_rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(cell))

    sep = "+-" + "-+-".join("-" * w for w in widths) + "-+"
    lines = [sep]
    header_line = "| " + " | ".join(col.ljust(widths[i]) for i, col in enumerate(columns_list)) + " |"
    lines.append(header_line)
    lines.append(sep)
    for row in projected_rows:
        row_line = "| " + " | ".join(cell.ljust(widths[i]) for i, cell in enumerate(row)) + " |"
        lines.append(row_line)
    lines.append(sep)
    return "\n".join(lines)
