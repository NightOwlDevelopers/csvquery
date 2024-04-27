from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Optional, Dict
from .errors import QueryExecutionError


class Expr(ABC):
    """Abstract base class for expressions evaluated against a CSV row."""

    @abstractmethod
    def eval(self, row: Dict[str, str]) -> Any:
        """Evaluate against a row dict mapping column name → raw string value."""


@dataclass
class LiteralExpr(Expr):
    """A constant literal value (string, int, or float)."""
    value: Any

    def eval(self, row: Dict[str, str]) -> Any:
        return self.value


@dataclass
class ColumnExpr(Expr):
    """A reference to a named column in the current row."""
    name: str

    def eval(self, row: Dict[str, str]) -> Any:
        if self.name not in row:
            raise QueryExecutionError(f"Column not found in row: {self.name}")
        return row[self.name]


@dataclass
class UnaryOpExpr(Expr):
    """Unary operator applied to a sub-expression (currently supports '-' and 'NOT')."""
    op: str
    operand: Expr

    def eval(self, row: Dict[str, str]) -> Any:
        val = self.operand.eval(row)
        if self.op == '-':
            return -_coerce_numeric(val)
        if self.op.upper() == 'NOT':
            return not bool(val)
        raise QueryExecutionError(f"Unknown unary operator: {self.op}")


@dataclass
class BinOpExpr(Expr):
    """Binary operation: arithmetic (+, -, *, /) or comparison (==, !=, <, <=, >, >=)."""
    left: Expr
    op: str
    right: Expr

    def eval(self, row: Dict[str, str]) -> Any:
        lv = self.left.eval(row)
        rv = self.right.eval(row)
        if self.op == '+':
            return _coerce_numeric(lv) + _coerce_numeric(rv)
        if self.op == '-':
            return _coerce_numeric(lv) - _coerce_numeric(rv)
        if self.op == '*':
            return _coerce_numeric(lv) * _coerce_numeric(rv)
        if self.op == '/':
            denom = _coerce_numeric(rv)
            if denom == 0:
                raise QueryExecutionError("Division by zero in expression")
            return _coerce_numeric(lv) / denom
        if self.op == '%':
            denom = _coerce_numeric(rv)
            if denom == 0:
                raise QueryExecutionError("Modulo by zero in expression")
            return _coerce_numeric(lv) % denom
        if self.op == '==':
            return _compare(lv, rv) == 0
        if self.op == '!=':
            return _compare(lv, rv) != 0
        if self.op == '<':
            return _compare(lv, rv) < 0
        if self.op == '<=':
            return _compare(lv, rv) <= 0
        if self.op == '>':
            return _compare(lv, rv) > 0
        if self.op == '>=':
            return _compare(lv, rv) >= 0
        if self.op.upper() == 'AND':
            return bool(lv) and bool(rv)
        if self.op.upper() == 'OR':
            return bool(lv) or bool(rv)
        raise QueryExecutionError(f"Unknown operator: {self.op}")


def _coerce_numeric(val: Any) -> float:
    if isinstance(val, (int, float)):
        return float(val)
    try:
        return float(str(val))
    except (ValueError, TypeError):
        raise QueryExecutionError(f"Cannot use '{val}' as a numeric value in expression")


def _compare(a: Any, b: Any) -> int:
    """Compare two values; returns -1, 0, or 1 (numeric-aware)."""
    try:
        fa, fb = float(str(a)), float(str(b))
        if fa < fb:
            return -1
        if fa > fb:
            return 1
        return 0
    except (ValueError, TypeError):
        sa, sb = str(a), str(b)
        if sa < sb:
            return -1
        if sa > sb:
            return 1
        return 0


def eval_expr(row: Dict[str, str], expr: Expr, schema: Optional[Any] = None) -> Any:
    """
    Evaluate an expression against a row.
    When schema is provided, ColumnExpr values are coerced to their declared type.
    """
    result = expr.eval(row)
    if schema is not None and isinstance(expr, ColumnExpr):
        col_def = schema.get_column(expr.name)
        if col_def is not None:
            from .types import coerce_value
            try:
                return coerce_value(str(result), col_def.col_type)
            except (ValueError, TypeError):
                return result
    return result


def row_to_dict(headers: list, row: list) -> Dict[str, str]:
    """Convert parallel header and row lists into a column→value dict."""
    d: Dict[str, str] = {}
    for i, header in enumerate(headers):
        d[header] = row[i] if i < len(row) else ''
    return d
