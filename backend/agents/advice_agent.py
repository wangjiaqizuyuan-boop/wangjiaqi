class AdviceAgent:
    """建议智能体：根据风险等级输出学习策略。"""

    def generate_advice(self, task: dict, risk_level: str) -> dict:
        course = task.get("course_name", "课程")
        task_name = task.get("task_name", "任务")
        if risk_level == "高风险":
            return {
                "risk_level": risk_level,
                "advice": f"{course}《{task_name}》已接近高风险，请今天优先推进。",
                "priority": "P1：立即处理",
                "time_strategy": "采用压缩时间块，先完成可提交版本，再补充细节。",
                "review_strategy": "只复习与提交要求直接相关的重点，避免无目标通读。",
                "breakdown_strategy": "拆成资料准备、主体完成、检查提交三步，每步设定明确结束标准。",
            }
        if risk_level == "中风险":
            return {
                "risk_level": risk_level,
                "advice": f"{course}《{task_name}》需要稳定推进，避免拖到截止前集中赶工。",
                "priority": "P2：本周重点",
                "time_strategy": "每天安排固定学习块，优先解决难度最高的小模块。",
                "review_strategy": "采用错题或问题清单复习，每次学习后做 5 分钟总结。",
                "breakdown_strategy": "按章节、功能或报告结构拆分，逐项打勾完成。",
            }
        return {
            "risk_level": risk_level,
            "advice": f"{course}《{task_name}》当前风险较低，可以按常规节奏推进。",
            "priority": "P3：正常推进",
            "time_strategy": "保持稳定学习频率，截止前预留半天检查。",
            "review_strategy": "以巩固和查漏补缺为主，保持完成度记录。",
            "breakdown_strategy": "维持现有计划，完成后进行一次质量复核。",
        }

    @staticmethod
    def llm_prompt_template(task: dict, risk_level: str) -> str:
        """预留给大语言模型 API 的提示词模板，本项目默认不依赖外部 API。"""
        return f"请根据任务 {task} 和风险等级 {risk_level} 生成学习建议。"
