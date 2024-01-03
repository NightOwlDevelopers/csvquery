import math
from .errors import QueryExecutionError

_VALID_AGGS = {"sum", "avg", "count", "min", "max"}


def apply_aggregation(headers: list, filtered_rows: list, agg: str, agg_column: str) -> str:
    if not agg_column:
        raise QueryExecutionError("Aggregation column must be specified with --agg")

    if agg_column not in headers:
        raise QueryExecutionError(f"Aggregation column not found: {agg_column}")

    agg_idx = headers.index(agg_column)

    if agg == "count":
        return str(len(filtered_rows))

    if agg == "sum":
        total = 0.0
        for row in filtered_rows:
            if len(row) <= agg_idx or row[agg_idx] == '':
                raise QueryExecutionError("Empty value in aggregation column")
            val_str = row[agg_idx]
            try:
                total += float(val_str)
            except ValueError:
                raise QueryExecutionError(f"Invalid numeric value for aggregation: {val_str}")
        if total.is_integer():
            return str(int(total))
        return str(total)

    if agg == "avg":
        total = 0.0
        count = len(filtered_rows)
        for row in filtered_rows:
            if len(row) <= agg_idx or row[agg_idx] == '':
                raise QueryExecutionError("Empty value in aggregation column")
            val_str = row[agg_idx]
            try:
                total += float(val_str)
            except ValueError:
                raise QueryExecutionError(f"Invalid numeric value for aggregation: {val_str}")
        if count == 0:
            return "NaN"
        avg_val = total / count
        rounded = round(avg_val, 2)
        return f"{rounded:.2f}"

    if agg == "min":
        min_val: float | None = None
        for row in filtered_rows:
            if len(row) <= agg_idx or row[agg_idx] == '':
                raise QueryExecutionError("Empty value in aggregation column")
            try:
                fval = float(row[agg_idx])
            except ValueError:
                raise QueryExecutionError(f"Invalid numeric value for aggregation: {row[agg_idx]}")
            if min_val is None or fval < min_val:
                min_val = fval
        if min_val is None:
            return "NaN"
        if min_val == math.floor(min_val):
            return str(int(min_val))
        return str(min_val)

    if agg == "max":
        max_val: float | None = None
        for row in filtered_rows:
            if len(row) <= agg_idx or row[agg_idx] == '':
                raise QueryExecutionError("Empty value in aggregation column")
            try:
                fval = float(row[agg_idx])
            except ValueError:
                raise QueryExecutionError(f"Invalid numeric value for aggregation: {row[agg_idx]}")
            if max_val is None or fval > max_val:
                max_val = fval
        if max_val is None:
            return "NaN"
        if max_val == math.floor(max_val):
            return str(int(max_val))
        return str(max_val)

    raise QueryExecutionError(f"Invalid aggregation function: {agg}")
