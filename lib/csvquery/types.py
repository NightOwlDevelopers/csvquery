from enum import Enum
from datetime import date, datetime
from typing import Optional

class CsvType(Enum):
    STRING = "string"
    INTEGER = "integer"
    FLOAT = "float"
    BOOLEAN = "boolean"
    DATE = "date"

BOOLEAN_TRUE_VALUES = frozenset({'true', 'yes', 'on', '1'})
BOOLEAN_FALSE_VALUES = frozenset({'false', 'no', 'off', '0'})

DATE_FORMATS = [
    "%Y-%m-%d",
    "%d/%m/%Y",
    "%m/%d/%Y",
    "%d-%m-%Y",
    "%Y/%m/%d",
]


def parse_date(s: str) -> Optional[date]:
    """Try to parse a string as a date in any of the supported formats."""
    s = s.strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    return None


def _is_integer(s: str) -> bool:
    s = s.strip()
    if not s:
        return False
    try:
        int(s)
        return True
    except ValueError:
        return False


def _is_float(s: str) -> bool:
    s = s.strip()
    if not s:
        return False
    try:
        float(s)
        return True
    except ValueError:
        return False


def _is_boolean(s: str) -> bool:
    return s.strip().lower() in (BOOLEAN_TRUE_VALUES | BOOLEAN_FALSE_VALUES)


def _is_date(s: str) -> bool:
    return parse_date(s) is not None


def infer_type(s: str) -> CsvType:
    """Infer the most specific CsvType for a string value."""
    if not s or s.strip() == '':
        return CsvType.STRING
    stripped = s.strip()
    if _is_boolean(stripped):
        return CsvType.BOOLEAN
    if _is_integer(stripped):
        return CsvType.INTEGER
    if _is_float(stripped):
        return CsvType.FLOAT
    if _is_date(stripped):
        return CsvType.DATE
    return CsvType.STRING


def coerce_value(raw: str, typ: CsvType):
    """Coerce a raw string to the given CsvType's Python native type."""
    if raw is None or raw.strip() == '':
        return None
    s = raw.strip()
    if typ == CsvType.INTEGER:
        try:
            return int(s)
        except ValueError:
            raise ValueError(f"Cannot coerce '{s}' to INTEGER")
    elif typ == CsvType.FLOAT:
        try:
            return float(s)
        except ValueError:
            raise ValueError(f"Cannot coerce '{s}' to FLOAT")
    elif typ == CsvType.BOOLEAN:
        lv = s.lower()
        if lv in BOOLEAN_TRUE_VALUES:
            return True
        if lv in BOOLEAN_FALSE_VALUES:
            return False
        raise ValueError(f"Cannot coerce '{s}' to BOOLEAN")
    elif typ == CsvType.DATE:
        d = parse_date(s)
        if d is None:
            raise ValueError(f"Cannot coerce '{s}' to DATE")
        return d
    return s
