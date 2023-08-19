import functools
from typing import List, Optional, Tuple
from .errors import QueryExecutionError


def apply_where(headers: list, data_rows: list, where_clause: str) -> list:
    if not where_clause:
        return data_rows

    if '=' not in where_clause:
        raise QueryExecutionError(f"Invalid WHERE clause format (expected key=value): {where_clause}")

    where_col, where_val = where_clause.split('=', 1)
    if where_col not in headers:
        raise QueryExecutionError(f"WHERE column not found: {where_col}")

    col_idx = headers.index(where_col)
    return [r for r in data_rows if len(r) > col_idx and r[col_idx] == where_val]


def apply_distinct(headers: list, rows: list, columns: Optional[List[str]] = None) -> list:
    """Remove duplicate rows. If columns is given, deduplicate only by those columns."""
    if columns:
        key_indices = []
        for col in columns:
            if col not in headers:
                raise QueryExecutionError(f"DISTINCT column not found: {col}")
            key_indices.append(headers.index(col))
        seen: set = set()
        result = []
        for row in rows:
            key = tuple(row[i] if i < len(row) else '' for i in key_indices)
            if key not in seen:
                seen.add(key)
                result.append(row)
        return result
    else:
        seen = set()
        result = []
        for row in rows:
            key = tuple(row)
            if key not in seen:
                seen.add(key)
                result.append(row)
        return result


def parse_order_spec(spec_str: str) -> List[Tuple[str, str]]:
    """
    Parse an ORDER BY specification string.
    Format: 'col1 asc,col2 desc' (direction defaults to 'asc').
    """
    specs: List[Tuple[str, str]] = []
    for part in spec_str.split(','):
        part = part.strip()
        if not part:
            continue
        tokens = part.split()
        if len(tokens) == 1:
            specs.append((tokens[0], 'asc'))
        elif len(tokens) == 2 and tokens[1].lower() in ('asc', 'desc'):
            specs.append((tokens[0], tokens[1].lower()))
        else:
            raise QueryExecutionError(f"Invalid ORDER BY spec: {part!r}")
    return specs


def apply_order_by(headers: list, rows: list, order_specs: List[Tuple[str, str]]) -> list:
    """
    Sort rows by one or more columns.
    order_specs is a list of (column_name, 'asc'|'desc') tuples.
    Numeric values are compared numerically; strings fall back to lexicographic order.
    """
    if not order_specs:
        return rows

    indices: List[Tuple[int, str]] = []
    for col_name, direction in order_specs:
        if col_name not in headers:
            raise QueryExecutionError(f"ORDER BY column not found: {col_name}")
        indices.append((headers.index(col_name), direction.lower()))

    def cmp_rows(a: list, b: list) -> int:
        for idx, direction in indices:
            av = a[idx] if idx < len(a) else ''
            bv = b[idx] if idx < len(b) else ''
            try:
                af, bf = float(av), float(bv)
                if af < bf:
                    diff = -1
                elif af > bf:
                    diff = 1
                else:
                    diff = 0
            except ValueError:
                if av < bv:
                    diff = -1
                elif av > bv:
                    diff = 1
                else:
                    diff = 0
            if diff != 0:
                return diff if direction == 'asc' else -diff
        return 0

    return sorted(rows, key=functools.cmp_to_key(cmp_rows))


def apply_limit_offset(rows: list, limit: Optional[int], offset: Optional[int]) -> list:
    """Apply OFFSET then LIMIT to a row sequence."""
    if offset is not None and offset > 0:
        rows = rows[offset:]
    if limit is not None and limit >= 0:
        rows = rows[:limit]
    return rows


def apply_pipeline(
    headers: list,
    rows: list,
    where_clause: Optional[str] = None,
    distinct: bool = False,
    order_specs: Optional[List[Tuple[str, str]]] = None,
    limit: Optional[int] = None,
    offset: Optional[int] = None,
) -> list:
    """
    Convenience wrapper that runs WHERE → DISTINCT → ORDER BY → OFFSET → LIMIT
    in the standard SQL evaluation order.
    """
    rows = apply_where(headers, rows, where_clause or '')
    if distinct:
        rows = apply_distinct(headers, rows)
    if order_specs:
        rows = apply_order_by(headers, rows, order_specs)
    if limit is not None or offset is not None:
        rows = apply_limit_offset(rows, limit, offset)
    return rows
