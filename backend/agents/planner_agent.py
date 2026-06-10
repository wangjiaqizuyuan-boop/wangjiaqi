from __future__ import annotations

from datetime import date, timedelta

import pandas as pd


class PlannerAgent:
    """Generate daily study plans from task constraints."""

    def generate_plan_for_task(self, task: dict, today: date | None = None) -> dict:
        today = today or date.today()
        deadline = pd.to_datetime(task["deadline"]).date()
        days_remaining = max((deadline - today).days, 0)
        available_days = max(days_remaining + 1, 1)
        estimated_hours = float(task.get("estimated_hours", 0))
        completion_rate = float(task.get("completion_rate", 0))
        daily_available_hours = max(float(task.get("daily_available_hours", 0.1)), 0.1)
        remaining_hours = max(estimated_hours * (1 - completion_rate / 100), 0)

        if completion_rate >= 100 or remaining_hours <= 0:
            return {
                "days_remaining": days_remaining,
                "remaining_hours": 0,
                "daily_plan": [],
                "plan_summary": "任务已完成，建议保留少量时间复查提交记录。",
                "strategy": "已完成",
            }

        required_per_day = remaining_hours / available_days
        compressed = required_per_day > daily_available_hours
        plan_hours = daily_available_hours if compressed else required_per_day

        daily_plan = []
        unfinished = remaining_hours
        for offset in range(available_days):
            planned_hours = min(plan_hours, unfinished)
            daily_plan.append(
                {
                    "date": (today + timedelta(days=offset)).isoformat(),
                    "planned_hours": round(planned_hours, 2),
                    "focus": self._focus(task.get("task_type", "任务"), offset, available_days),
                }
            )
            unfinished = max(unfinished - planned_hours, 0)

        strategy = "压缩计划" if compressed else "常规计划"
        summary = (
            f"剩余约 {round(remaining_hours, 2)} 小时，距离截止还有 {days_remaining} 天。"
            f"建议采用{strategy}，每天投入约 {round(plan_hours, 2)} 小时。"
        )
        if compressed:
            summary += " 当前每日可用时间偏紧，应优先完成可提交版本，并适当增加学习时长。"

        return {
            "days_remaining": days_remaining,
            "remaining_hours": round(remaining_hours, 2),
            "daily_plan": daily_plan,
            "plan_summary": summary,
            "strategy": strategy,
        }

    @staticmethod
    def _focus(task_type: str, offset: int, total_days: int) -> str:
        if total_days <= 1:
            return f"集中完成{task_type}核心内容并检查。"
        if offset == 0:
            return f"拆解{task_type}要求，完成资料和思路准备。"
        if offset == total_days - 1:
            return f"完成{task_type}收尾、复查和提交。"
        return f"推进{task_type}主体内容，记录问题并及时调整。"
