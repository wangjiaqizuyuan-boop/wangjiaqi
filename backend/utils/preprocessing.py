from __future__ import annotations

from datetime import date

import numpy as np
import pandas as pd


DIFFICULTY_MAP = {"低": 1, "中": 2, "高": 3}
FEATURE_COLUMNS = [
    "estimated_hours",
    "difficulty_level_encoded",
    "completion_rate",
    "daily_available_hours",
    "days_remaining",
    "task_type_encoded",
]


def clean_learning_data(df: pd.DataFrame, today: date | None = None) -> pd.DataFrame:
    """Clean task data and derive days remaining."""
    today = today or date.today()
    cleaned = df.copy()

    cleaned["deadline"] = pd.to_datetime(cleaned["deadline"], errors="coerce")
    cleaned["estimated_hours"] = pd.to_numeric(cleaned["estimated_hours"], errors="coerce")
    cleaned["completion_rate"] = pd.to_numeric(cleaned["completion_rate"], errors="coerce")
    cleaned["daily_available_hours"] = pd.to_numeric(cleaned["daily_available_hours"], errors="coerce")
    cleaned["actual_finished"] = pd.to_numeric(cleaned.get("actual_finished", 0), errors="coerce").fillna(0).astype(int)
    cleaned["overdue_risk"] = pd.to_numeric(cleaned.get("overdue_risk", 0), errors="coerce").fillna(0).astype(int)

    cleaned["difficulty_level"] = cleaned["difficulty_level"].fillna("中").astype(str).str.strip()
    cleaned.loc[~cleaned["difficulty_level"].isin(DIFFICULTY_MAP), "difficulty_level"] = "中"
    cleaned["task_type"] = cleaned["task_type"].fillna("其他").astype(str).str.strip()

    cleaned["estimated_hours"] = cleaned["estimated_hours"].fillna(cleaned["estimated_hours"].median()).clip(lower=0.5)
    cleaned["completion_rate"] = cleaned["completion_rate"].fillna(0).clip(lower=0, upper=100)
    cleaned["daily_available_hours"] = cleaned["daily_available_hours"].fillna(1).clip(lower=0.1)

    cleaned["days_remaining"] = cleaned["deadline"].dt.date.apply(
        lambda deadline: max((deadline - today).days, 0) if pd.notna(deadline) else 0
    )
    return cleaned


def encode_learning_data(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Encode difficulty and task type features."""
    encoded = df.copy()
    encoded["difficulty_level_encoded"] = encoded["difficulty_level"].map(DIFFICULTY_MAP).fillna(2).astype(int)
    task_types = sorted(encoded["task_type"].astype(str).unique().tolist())
    task_type_map = {name: index for index, name in enumerate(task_types)}
    encoded["task_type_encoded"] = encoded["task_type"].map(task_type_map).fillna(-1).astype(int)
    return encoded, {"difficulty_level": DIFFICULTY_MAP.copy(), "task_type": task_type_map}


def build_feature_matrix(df: pd.DataFrame) -> np.ndarray:
    """Build the feature matrix used by the classifier."""
    return df[FEATURE_COLUMNS].to_numpy()


def preprocess_for_model(
    df: pd.DataFrame, today: date | None = None
) -> tuple[pd.DataFrame, np.ndarray, np.ndarray, dict]:
    """Clean, encode, and convert the dataset for model training."""
    cleaned = clean_learning_data(df, today=today)
    encoded, encoders = encode_learning_data(cleaned)
    x = build_feature_matrix(encoded)
    y = encoded["overdue_risk"].astype(int).to_numpy()
    return encoded, x, y, encoders


def prepare_single_task_features(task: dict, encoders: dict, today: date | None = None) -> np.ndarray:
    """Convert a single task payload into model features."""
    task_df = pd.DataFrame([task])
    cleaned = clean_learning_data(task_df, today=today)
    cleaned["difficulty_level_encoded"] = cleaned["difficulty_level"].map(
        encoders.get("difficulty_level", DIFFICULTY_MAP)
    ).fillna(2).astype(int)
    cleaned["task_type_encoded"] = cleaned["task_type"].map(encoders.get("task_type", {})).fillna(-1).astype(int)
    return build_feature_matrix(cleaned)
