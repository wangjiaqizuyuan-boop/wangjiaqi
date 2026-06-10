from __future__ import annotations

from datetime import date

import pandas as pd

from utils.preprocessing import DIFFICULTY_MAP, prepare_single_task_features


class RiskEvaluatorAgent:
    """Combine heuristics and model predictions into a risk level."""

    def evaluate_task(self, task: dict, model_bundle: dict | None = None, today: date | None = None) -> dict:
        today = today or date.today()
        deadline = pd.to_datetime(task["deadline"]).date()
        days_remaining = max((deadline - today).days, 0)
        estimated_hours = float(task.get("estimated_hours", 0))
        completion_rate = float(task.get("completion_rate", 0))
        daily_available_hours = max(float(task.get("daily_available_hours", 0.1)), 0.1)
        difficulty_score = DIFFICULTY_MAP.get(str(task.get("difficulty_level", "中")), 2)
        remaining_hours = max(estimated_hours * (1 - completion_rate / 100), 0)
        capacity = max(days_remaining, 1) * daily_available_hours
        pressure_ratio = remaining_hours / capacity if capacity else 999

        score = min(pressure_ratio * 40, 45) + difficulty_score * 10
        score += 20 if days_remaining <= 2 else 10 if days_remaining <= 5 else 0
        score += 15 if completion_rate < 30 else 8 if completion_rate < 60 else 0
        score = min(score, 100)

        if score >= 70:
            risk_level = "高风险"
            priority = "P1"
        elif score >= 45:
            risk_level = "中风险"
            priority = "P2"
        else:
            risk_level = "低风险"
            priority = "P3"

        model_prediction = None
        model_probability = None
        if model_bundle and model_bundle.get("model") is not None:
            features = prepare_single_task_features(task, model_bundle.get("encoders", {}), today=today)
            model = model_bundle["model"]
            model_prediction = int(model.predict(features)[0])
            if hasattr(model, "predict_proba") and len(model.classes_) > 1:
                class_index = list(model.classes_).index(1)
                model_probability = float(model.predict_proba(features)[0][class_index])

            if model_prediction == 1 and risk_level == "低风险":
                risk_level = "中风险"
                priority = "P2"
            if model_prediction == 1 and (model_probability is None or model_probability >= 0.65):
                risk_level = "高风险"
                priority = "P1"

        return {
            "course_name": task.get("course_name", ""),
            "task_name": task.get("task_name", ""),
            "risk_level": risk_level,
            "priority": priority,
            "days_remaining": days_remaining,
            "remaining_hours": round(remaining_hours, 2),
            "pressure_ratio": round(pressure_ratio, 2),
            "rule_score": round(score, 2),
            "model_prediction": model_prediction,
            "model_probability": round(model_probability, 4) if model_probability is not None else None,
        }

    def evaluate_tasks(self, tasks: list[dict], model_bundle: dict | None = None) -> list[dict]:
        order = {"高风险": 3, "中风险": 2, "低风险": 1}
        results = [self.evaluate_task(task, model_bundle=model_bundle) for task in tasks]
        return sorted(results, key=lambda item: (-order[item["risk_level"]], item["days_remaining"]))
