from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from .types import CsvType, infer_type


@dataclass
class ColumnDef:
    """Definition of a single CSV column with name, type, and nullability."""
    name: str
    col_type: CsvType
    nullable: bool = True

    def __repr__(self) -> str:
        nullable_str = "nullable" if self.nullable else "not null"
        return f"ColumnDef(name={self.name!r}, type={self.col_type.value}, {nullable_str})"


@dataclass
class Schema:
    """Schema for a CSV file: an ordered list of column definitions."""
    columns: List[ColumnDef] = field(default_factory=list)

    def get_column(self, name: str) -> Optional[ColumnDef]:
        """Return the ColumnDef for the given name, or None."""
        for col in self.columns:
            if col.name == name:
                return col
        return None

    def column_names(self) -> List[str]:
        """Return all column names in schema order."""
        return [col.name for col in self.columns]

    def column_types(self) -> Dict[str, CsvType]:
        """Return a mapping of column name → CsvType."""
        return {col.name: col.col_type for col in self.columns}

    def has_column(self, name: str) -> bool:
        return self.get_column(name) is not None

    def __repr__(self) -> str:
        col_strs = ", ".join(repr(c) for c in self.columns)
        return f"Schema([{col_strs}])"

    def to_dict(self) -> Dict[str, Any]:
        """Serialise schema to a plain dictionary."""
        return {
            "columns": [
                {
                    "name": c.name,
                    "type": c.col_type.value,
                    "nullable": c.nullable,
                }
                for c in self.columns
            ]
        }

    def format_table(self) -> str:
        """Return a human-readable table of column definitions."""
        if not self.columns:
            return "(empty schema)"
        rows = [("COLUMN", "TYPE", "NULLABLE")]
        for col in self.columns:
            rows.append((col.name, col.col_type.value, "yes" if col.nullable else "no"))
        widths = [max(len(r[i]) for r in rows) for i in range(3)]
        sep = "+-" + "-+-".join("-" * w for w in widths) + "-+"
        lines = [sep]
        for i, row in enumerate(rows):
            line = "| " + " | ".join(cell.ljust(widths[j]) for j, cell in enumerate(row)) + " |"
            lines.append(line)
            if i == 0:
                lines.append(sep)
        lines.append(sep)
        return "\n".join(lines)


def infer_schema(rows: list) -> Schema:
    """Infer a Schema from CSV rows. The first row is treated as headers."""
    if not rows or len(rows) < 2:
        return Schema()
    headers = rows[0]
    data_rows = rows[1:]
    num_cols = len(headers)

    type_votes: List[Dict[CsvType, int]] = [{} for _ in range(num_cols)]
    null_flags: List[bool] = [False] * num_cols

    for row in data_rows:
        for i in range(num_cols):
            if i >= len(row) or row[i].strip() == '':
                null_flags[i] = True
                continue
            t = infer_type(row[i])
            type_votes[i][t] = type_votes[i].get(t, 0) + 1

    columns = []
    for i, header in enumerate(headers):
        votes = type_votes[i]
        if not votes:
            col_type = CsvType.STRING
        elif CsvType.STRING in votes:
            col_type = CsvType.STRING
        elif CsvType.FLOAT in votes and CsvType.INTEGER in votes:
            col_type = CsvType.FLOAT
        elif CsvType.FLOAT in votes:
            col_type = CsvType.FLOAT
        elif CsvType.INTEGER in votes:
            col_type = CsvType.INTEGER
        elif CsvType.BOOLEAN in votes:
            col_type = CsvType.BOOLEAN
        elif CsvType.DATE in votes:
            col_type = CsvType.DATE
        else:
            col_type = CsvType.STRING
        columns.append(ColumnDef(name=header, col_type=col_type, nullable=null_flags[i]))

    return Schema(columns=columns)
