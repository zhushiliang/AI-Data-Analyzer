"""CSV/JSON data parser and analyzer."""
import csv
import json
import io
import statistics
from collections import Counter


def parse_csv(content: str) -> list[dict]:
    reader = csv.DictReader(io.StringIO(content))
    return [dict(row) for row in reader]


def parse_json(content: str) -> list[dict]:
    data = json.loads(content)
    if isinstance(data, list):
        return data
    return [data]


def analyze_columns(data: list[dict]) -> dict:
    if not data:
        return {"columns": [], "row_count": 0}

    columns = {}
    for key in data[0].keys():
        values = [row.get(key, "") for row in data]
        non_empty = [v for v in values if v]

        col_info = {
            "name": key,
            "non_empty_count": len(non_empty),
            "empty_count": len(values) - len(non_empty),
        }

        numeric_values = []
        for v in non_empty:
            try:
                numeric_values.append(float(v))
            except (ValueError, TypeError):
                pass

        if len(numeric_values) > len(non_empty) * 0.8:
            col_info["type"] = "numeric"
            col_info["stats"] = {
                "min": min(numeric_values),
                "max": max(numeric_values),
                "mean": round(statistics.mean(numeric_values), 2),
                "median": round(statistics.median(numeric_values), 2),
                "std": round(statistics.stdev(numeric_values), 2) if len(numeric_values) > 1 else 0,
            }
        else:
            col_info["type"] = "text"
            value_counts = Counter(non_empty)
            col_info["top_values"] = value_counts.most_common(5)

        columns[key] = col_info

    return {"columns": columns, "row_count": len(data)}


def get_preview(data: list[dict], n: int = 5) -> list[dict]:
    return data[:n]


def detect_anomalies(data: list[dict]) -> list[dict]:
    anomalies = []
    for key in data[0].keys():
        numeric_values = []
        for row in data:
            try:
                numeric_values.append(float(row.get(key, 0)))
            except (ValueError, TypeError):
                continue

        if len(numeric_values) < 3:
            continue

        mean = statistics.mean(numeric_values)
        std = statistics.stdev(numeric_values) if len(numeric_values) > 1 else 0
        if std == 0:
            continue

        for i, val in enumerate(numeric_values):
            z_score = (val - mean) / std
            if abs(z_score) > 2:
                anomalies.append({
                    "column": key,
                    "row_index": i,
                    "value": val,
                    "z_score": round(z_score, 2),
                    "type": "outlier",
                })

    return anomalies[:20]
