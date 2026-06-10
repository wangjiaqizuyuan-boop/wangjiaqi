from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"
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
    """创建项目运行所需目录。"""
    for directory in [DATA_DIR, OUTPUT_DIR, CHART_DIR, PREDICTION_DIR]:
        directory.mkdir(parents=True, exist_ok=True)


def load_csv_data(file_path: str | Path) -> pd.DataFrame:
    """读取 CSV 并检查字段完整性。"""
    ensure_directories()
    df = pd.read_csv(file_path)
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    if missing_columns:
        raise ValueError(f"CSV 缺少必要字段：{', '.join(missing_columns)}")
    return df


def load_demo_data() -> pd.DataFrame:
    """读取演示数据。演示数据仅用于课程展示，正式提交时应替换为自行收集的数据。"""
    return load_csv_data(DATA_DIR / "learning_tasks_demo.csv")


def save_dataframe(df: pd.DataFrame, file_path: str | Path) -> Path:
    """保存 DataFrame 到 CSV。"""
    ensure_directories()
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False, encoding="utf-8-sig")
    return path


def dataframe_to_records(df: pd.DataFrame) -> list[dict]:
    """将 DataFrame 转为 JSON 友好的记录列表。"""
    safe_df = df.copy()
    for column in safe_df.columns:
        if pd.api.types.is_datetime64_any_dtype(safe_df[column]):
            safe_df[column] = safe_df[column].dt.strftime("%Y-%m-%d")
    return safe_df.fillna("").to_dict("records")
