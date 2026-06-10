from __future__ import annotations

import pandas as pd

from utils.data_loader import REQUIRED_COLUMNS


class TaskParserAgent:
    """Validate task data and normalize single-task payloads."""

    def parse_dataframe(self, df: pd.DataFrame) -> dict:
        missing_columns = [column for column in REQUIRED_COLUMNS if column not in df.columns]
        missing_values = []
        if not missing_columns:
            missing_values = [
                f"字段 {column} 存在缺失值，请补充。"
                for column in REQUIRED_COLUMNS
                if df[column].isna().any()
            ]
        return {
            "is_valid": len(missing_columns) == 0,
            "missing_columns": missing_columns,
            "missing_value_tips": missing_values,
            "row_count": int(len(df)),
            "columns": list(df.columns),
        }

    def normalize_task(self, task: dict) -> dict:
        normalized = task.copy()
        normalized.setdefault("student_id", "FORM")
        normalized.setdefault("task_type", "自定义")
        normalized.setdefault("actual_finished", 0)
        normalized.setdefault("overdue_risk", 0)
        return normalized
