import math
from abc import ABC, abstractmethod
from typing import Optional, List
from .errors import QueryExecutionError


class AggregateFn(ABC):
    """Abstract base class for all aggregate functions."""

    @abstractmethod
    def step(self, val: str) -> None:
        """Accumulate a single string value from a column."""

    @abstractmethod
    def finalize(self) -> str:
        """Return the aggregate result as a string."""

    def reset(self) -> None:
        """Reset internal state so the instance can be reused."""
        self.__init__()  # type: ignore[misc]


class CountAgg(AggregateFn):
    """COUNT — counts rows that were stepped through (ignoring value content)."""

    def __init__(self) -> None:
        self._count = 0

    def step(self, val: str) -> None:
        self._count += 1

    def finalize(self) -> str:
        return str(self._count)


class SumAgg(AggregateFn):
    """SUM — sums numeric string values.  Returns 0 for an empty column."""

    def __init__(self) -> None:
        self._total = 0.0
        self._count = 0

    def step(self, val: str) -> None:
        if val.strip() == '':
            raise QueryExecutionError("Empty value in aggregation column")
        try:
            self._total += float(val)
        except ValueError:
            raise QueryExecutionError(f"Invalid numeric value for aggregation: {val}")
        self._count += 1

    def finalize(self) -> str:
        if self._count == 0:
            return "0"
        if self._total == math.floor(self._total):
            return str(int(self._total))
        return str(self._total)


class AvgAgg(AggregateFn):
    """AVG — arithmetic mean using banker's rounding at 2 decimal places."""

    def __init__(self) -> None:
        self._total = 0.0
        self._count = 0

    def step(self, val: str) -> None:
        if val.strip() == '':
            raise QueryExecutionError("Empty value in aggregation column")
        try:
            self._total += float(val)
        except ValueError:
            raise QueryExecutionError(f"Invalid numeric value for aggregation: {val}")
        self._count += 1

    def finalize(self) -> str:
        if self._count == 0:
            return "NaN"
        avg_val = self._total / self._count
        rounded = round(avg_val, 2)
        return f"{rounded:.2f}"


class MinAgg(AggregateFn):
    """MIN — minimum numeric value in the column."""

    def __init__(self) -> None:
        self._min: Optional[float] = None
        self._count = 0

    def step(self, val: str) -> None:
        if val.strip() == '':
            raise QueryExecutionError("Empty value in aggregation column")
        try:
            fval = float(val)
        except ValueError:
            raise QueryExecutionError(f"Invalid numeric value for aggregation: {val}")
        if self._min is None or fval < self._min:
            self._min = fval
        self._count += 1

    def finalize(self) -> str:
        if self._count == 0:
            return "NaN"
        assert self._min is not None
        if self._min == math.floor(self._min):
            return str(int(self._min))
        return str(self._min)


class MaxAgg(AggregateFn):
    """MAX — maximum numeric value in the column."""

    def __init__(self) -> None:
        self._max: Optional[float] = None
        self._count = 0

    def step(self, val: str) -> None:
        if val.strip() == '':
            raise QueryExecutionError("Empty value in aggregation column")
        try:
            fval = float(val)
        except ValueError:
            raise QueryExecutionError(f"Invalid numeric value for aggregation: {val}")
        if self._max is None or fval > self._max:
            self._max = fval
        self._count += 1

    def finalize(self) -> str:
        if self._count == 0:
            return "NaN"
        assert self._max is not None
        if self._max == math.floor(self._max):
            return str(int(self._max))
        return str(self._max)


class StddevAgg(AggregateFn):
    """STDDEV — population standard deviation of numeric values."""

    def __init__(self) -> None:
        self._values: List[float] = []

    def step(self, val: str) -> None:
        if val.strip() == '':
            raise QueryExecutionError("Empty value in aggregation column")
        try:
            self._values.append(float(val))
        except ValueError:
            raise QueryExecutionError(f"Invalid numeric value for aggregation: {val}")

    def finalize(self) -> str:
        n = len(self._values)
        if n == 0:
            return "NaN"
        mean = sum(self._values) / n
        variance = sum((v - mean) ** 2 for v in self._values) / n
        stddev = math.sqrt(variance)
        if stddev == math.floor(stddev):
            return str(int(stddev))
        return f"{stddev:.6f}".rstrip('0').rstrip('.')


AGG_REGISTRY = {
    "sum": SumAgg,
    "avg": AvgAgg,
    "count": CountAgg,
    "min": MinAgg,
    "max": MaxAgg,
    "stddev": StddevAgg,
}


def make_aggregate(name: str) -> AggregateFn:
    """Factory: return a fresh AggregateFn instance for the named function."""
    cls = AGG_REGISTRY.get(name.lower())
    if cls is None:
        raise QueryExecutionError(f"Invalid aggregation function: {name}")
    return cls()


def run_aggregate(name: str, agg_idx: int, rows: list) -> str:
    """
    Run a named aggregate over rows[agg_idx] for each row.
    Handles the count-on-empty-set case uniformly.
    """
    fn = make_aggregate(name)
    if name == "count":
        for _ in rows:
            fn.step("")
        return fn.finalize()
    for row in rows:
        val = row[agg_idx] if agg_idx < len(row) else ''
        fn.step(val)
    return fn.finalize()
