from __future__ import annotations

from io import BytesIO
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from .data_loader import CHART_DIR, ensure_directories
from .preprocessing import clean_learning_data


plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "Arial Unicode MS", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def _save(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(path, dpi=160, bbox_inches="tight")
    plt.close()
    return path


def _save_to_buffer() -> bytes:
    buffer = BytesIO()
    plt.tight_layout()
    plt.savefig(buffer, dpi=160, bbox_inches="tight", format="png")
    plt.close()
    return buffer.getvalue()


def plot_course_task_counts(df: pd.DataFrame, output_dir: str | Path = CHART_DIR) -> Path:
    counts = df["course_name"].value_counts()
    plt.figure(figsize=(10, 5))
    counts.plot(kind="bar", color="#5266ff")
    plt.title("各课程任务数量")
    plt.xlabel("课程名称")
    plt.ylabel("任务数量")
    plt.xticks(rotation=45, ha="right")
    return _save(Path(output_dir) / "course_task_counts.png")


def plot_completion_distribution(df: pd.DataFrame, output_dir: str | Path = CHART_DIR) -> Path:
    plt.figure(figsize=(8, 5))
    plt.hist(df["completion_rate"], bins=10, color="#28c76f", edgecolor="white")
    plt.title("任务完成率分布")
    plt.xlabel("完成率（%）")
    plt.ylabel("任务数量")
    return _save(Path(output_dir) / "completion_distribution.png")


def plot_course_pressure(df: pd.DataFrame, output_dir: str | Path = CHART_DIR) -> Path:
    prepared = clean_learning_data(df)
    prepared["remaining_hours"] = prepared["estimated_hours"] * (1 - prepared["completion_rate"] / 100)
    pressure = prepared.groupby("course_name")["remaining_hours"].sum().sort_values(ascending=False)
    plt.figure(figsize=(10, 5))
    pressure.plot(kind="bar", color="#ff9f43")
    plt.title("不同课程学习压力")
    plt.xlabel("课程名称")
    plt.ylabel("剩余学习小时数")
    plt.xticks(rotation=45, ha="right")
    return _save(Path(output_dir) / "course_pressure.png")


def plot_risk_distribution(df: pd.DataFrame, output_dir: str | Path = CHART_DIR) -> Path:
    risk_col = "predicted_overdue_risk" if "predicted_overdue_risk" in df.columns else "overdue_risk"
    counts = df[risk_col].map({0: "低风险", 1: "高风险"}).value_counts()
    plt.figure(figsize=(7, 5))
    counts.plot(kind="bar", color=["#28c76f", "#ea5455"])
    plt.title("逾期风险分布")
    plt.xlabel("风险类别")
    plt.ylabel("任务数量")
    plt.xticks(rotation=0)
    return _save(Path(output_dir) / "risk_distribution.png")


def plot_daily_time_demand(df: pd.DataFrame, output_dir: str | Path = CHART_DIR) -> Path:
    prepared = clean_learning_data(df)
    prepared["remaining_hours"] = prepared["estimated_hours"] * (1 - prepared["completion_rate"] / 100)
    prepared["daily_required_hours"] = prepared["remaining_hours"] / prepared["days_remaining"].clip(lower=1)
    demand = prepared.groupby("course_name")["daily_required_hours"].sum().sort_values(ascending=False)
    plt.figure(figsize=(10, 5))
    demand.plot(kind="bar", color="#8f5cff")
    plt.title("每日学习时间需求")
    plt.xlabel("课程名称")
    plt.ylabel("每日需投入小时数")
    plt.xticks(rotation=45, ha="right")
    return _save(Path(output_dir) / "daily_time_demand.png")


def generate_all_charts(df: pd.DataFrame, output_dir: str | Path = CHART_DIR) -> dict[str, Path]:
    ensure_directories()
    return {
        "course_task_counts": plot_course_task_counts(df, output_dir),
        "completion_distribution": plot_completion_distribution(df, output_dir),
        "course_pressure": plot_course_pressure(df, output_dir),
        "risk_distribution": plot_risk_distribution(df, output_dir),
        "daily_time_demand": plot_daily_time_demand(df, output_dir),
    }


def render_chart_bytes(chart_key: str, df: pd.DataFrame) -> bytes:
    """Render a chart to PNG bytes for serverless responses."""
    if chart_key == "course_task_counts":
        counts = df["course_name"].value_counts()
        plt.figure(figsize=(10, 5))
        counts.plot(kind="bar", color="#5266ff")
        plt.title("各课程任务数量")
        plt.xlabel("课程名称")
        plt.ylabel("任务数量")
        plt.xticks(rotation=45, ha="right")
        return _save_to_buffer()

    if chart_key == "completion_distribution":
        plt.figure(figsize=(8, 5))
        plt.hist(df["completion_rate"], bins=10, color="#28c76f", edgecolor="white")
        plt.title("任务完成率分布")
        plt.xlabel("完成率（%）")
        plt.ylabel("任务数量")
        return _save_to_buffer()

    if chart_key == "course_pressure":
        prepared = clean_learning_data(df)
        prepared["remaining_hours"] = prepared["estimated_hours"] * (1 - prepared["completion_rate"] / 100)
        pressure = prepared.groupby("course_name")["remaining_hours"].sum().sort_values(ascending=False)
        plt.figure(figsize=(10, 5))
        pressure.plot(kind="bar", color="#ff9f43")
        plt.title("不同课程学习压力")
        plt.xlabel("课程名称")
        plt.ylabel("剩余学习小时数")
        plt.xticks(rotation=45, ha="right")
        return _save_to_buffer()

    if chart_key == "risk_distribution":
        risk_col = "predicted_overdue_risk" if "predicted_overdue_risk" in df.columns else "overdue_risk"
        counts = df[risk_col].map({0: "低风险", 1: "高风险"}).value_counts()
        plt.figure(figsize=(7, 5))
        counts.plot(kind="bar", color=["#28c76f", "#ea5455"])
        plt.title("逾期风险分布")
        plt.xlabel("风险类别")
        plt.ylabel("任务数量")
        plt.xticks(rotation=0)
        return _save_to_buffer()

    if chart_key == "daily_time_demand":
        prepared = clean_learning_data(df)
        prepared["remaining_hours"] = prepared["estimated_hours"] * (1 - prepared["completion_rate"] / 100)
        prepared["daily_required_hours"] = prepared["remaining_hours"] / prepared["days_remaining"].clip(lower=1)
        demand = prepared.groupby("course_name")["daily_required_hours"].sum().sort_values(ascending=False)
        plt.figure(figsize=(10, 5))
        demand.plot(kind="bar", color="#8f5cff")
        plt.title("每日学习时间需求")
        plt.xlabel("课程名称")
        plt.ylabel("每日需投入小时数")
        plt.xticks(rotation=45, ha="right")
        return _save_to_buffer()

    raise KeyError(f"Unknown chart key: {chart_key}")
