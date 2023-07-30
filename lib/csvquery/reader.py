import csv
import os
import io
from .errors import QueryExecutionError

def load_and_parse_csv(csv_path: str) -> list:
    if not os.path.exists(csv_path):
        raise QueryExecutionError(f"CSV file not found: {csv_path}")
        
    try:
        with open(csv_path, mode='r', encoding='utf-8', newline='') as f:
            content = f.read()
    except Exception as e:
        raise QueryExecutionError(f"Failed to read CSV file: {e}")
        
    reader = csv.reader(io.StringIO(content))
    try:
        rows = list(reader)
    except Exception as e:
        raise QueryExecutionError(f"CSV parse error: {e}")
        
    if not rows:
        raise QueryExecutionError("CSV file is empty")
        
    return rows
