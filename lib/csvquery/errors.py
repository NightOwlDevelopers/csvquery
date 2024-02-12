class CsvQueryError(Exception):
    """Base exception for all csvquery errors."""


class QueryExecutionError(CsvQueryError):
    """Raised when query execution fails (bad column, bad value, etc.)."""


class CsvParseError(CsvQueryError):
    """Raised when the CSV file cannot be parsed."""


class SchemaError(CsvQueryError):
    """Raised when schema inference or validation fails."""


class ExpressionError(CsvQueryError):
    """Raised when an expression cannot be evaluated."""


class ConfigurationError(CsvQueryError):
    """Raised when CLI options are inconsistent or missing."""
