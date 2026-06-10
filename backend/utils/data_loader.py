from __future__ import annotations

import os
import tempfile
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
WRITABLE_BASE_DIR = (
    Path(tempfile.gettempdir()) / "student_learning_ai_agent_web"
    if os.getenv("VERCEL")
    else BASE_DIR
)
OUTPUT_DIR = WRITABLE_BASE_DIR / "outputs"
CHART_DIR = OUTPUT_DIR / "charts"
PREDICTION_DIR = OUTPUT_DIR / "predictions"

REQUIRED_COLUMNS = [
    "student_id",
    "course_name",
    "task_name",
    "deadline",
    "estimated_hours",
    "difficulty_level",
    "completion_rate",
    "daily_available_hours",
    "task_type",
    "actual_finished",
    "overdue_risk",
]


def ensure_directories() -> None:
    """Create runtime directories for generated files."""
    for directory in [DATA_DIR, OUTPUT_DIR, CHART_DIR, PREDICTION_DIR]:
        directory.mkdir(parents=True, exist_ok=True)


def load_csv_data(file_path: str | Path) -> pd.DataFrame:
    """Load CSV data and validate required columns."""
    ensure_directories()
    path = Path(file_path)
    df = pd.read_csv(path)
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    if missing_columns:
        raise ValueError(f"CSV missing required columns: {', '.join(missing_columns)}")
    return df


def load_demo_data() -> pd.DataFrame:
    """Load demo data for the course project demo."""
    return load_csv_data(DATA_DIR / "learning_tasks_demo.csv")


def save_dataframe(df: pd.DataFrame, file_path: str | Path) -> Path:
    """Save a DataFrame to CSV in a writable runtime location."""
    ensure_directories()
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False, encoding="utf-8-sig")
    return path


def dataframe_to_records(df: pd.DataFrame) -> list[dict]:
    """Convert a DataFrame into JSON-friendly records."""
    safe_df = df.copy()
    for column in safe_df.columns:
        if pd.api.types.is_datetime64_any_dtype(safe_df[column]):
            safe_df[column] = safe_df[column].dt.strftime("%Y-%m-%d")
    return safe_df.fillna("").to_dict("records")
