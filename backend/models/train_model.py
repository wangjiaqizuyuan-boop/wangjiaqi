from __future__ import annotations

from pathlib import Path
import sys

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, precision_recall_fscore_support
from sklearn.model_selection import train_test_split


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from utils.data_loader import DATA_DIR, PREDICTION_DIR, load_csv_data, save_dataframe
from utils.preprocessing import preprocess_for_model


def train_model(csv_path: str | Path | None = None, df: pd.DataFrame | None = None) -> dict:
    """Train the overdue-risk classifier for the project demo."""
    if df is None:
        df = load_csv_data(csv_path or DATA_DIR / "learning_tasks_demo.csv")

    warning = "当前数据量较少，模型评估结果仅供演示参考。" if len(df) < 30 else ""
    encoded_df, x, y, encoders = preprocess_for_model(df)
    class_counts = pd.Series(y).value_counts()
    stratify = y if len(class_counts) > 1 and class_counts.min() >= 2 else None

    if len(class_counts) < 2:
        x_train, x_test, y_train, y_test = x, x, y, y
    else:
        x_train, x_test, y_train, y_test = train_test_split(
            x, y, test_size=0.25, random_state=42, stratify=stratify
        )

    model = RandomForestClassifier(
        n_estimators=90,
        max_depth=5,
        random_state=42,
        class_weight="balanced",
    )
    model.fit(x_train, y_train)

    y_pred = model.predict(x_test)
    precision, recall, f1_score, _ = precision_recall_fscore_support(
        y_test, y_pred, average="binary", zero_division=0
    )
    full_pred = model.predict(x)

    if hasattr(model, "predict_proba") and len(model.classes_) > 1:
        class_index = list(model.classes_).index(1)
        probabilities = model.predict_proba(x)[:, class_index]
    else:
        probabilities = full_pred

    prediction_df = encoded_df.copy()
    prediction_df["predicted_overdue_risk"] = full_pred
    prediction_df["risk_probability"] = probabilities
    prediction_path = save_dataframe(prediction_df, PREDICTION_DIR / "prediction_results.csv")

    metrics = {
        "accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
        "precision": round(float(precision), 4),
        "recall": round(float(recall), 4),
        "f1_score": round(float(f1_score), 4),
        "classification_report": classification_report(y_test, y_pred, zero_division=0),
        "sample_size": int(len(df)),
        "warning": warning,
    }

    return {
        "model": model,
        "encoders": encoders,
        "metrics": metrics,
        "prediction_df": prediction_df,
        "prediction_path": prediction_path,
    }


if __name__ == "__main__":
    result = train_model()
    print(result["metrics"])
    print(f"预测结果已保存：{result['prediction_path']}")
