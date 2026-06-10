class ReportAgent:
    """Generate report-ready summary text."""

    def generate_report_text(self, metrics: dict | None = None) -> str:
        metrics = metrics or {}
        return (
            "本系统面向大学生课程任务管理场景，围绕数据收集与准备、数据预处理、模型选择、"
            "模型训练、模型评估和结果可视化构建完整 AI 项目流程。系统通过任务解析智能体、"
            "学习计划智能体、风险评估智能体、建议智能体和报告智能体协同工作，实现从任务数据"
            "到学习规划建议的自动化处理。当前模型评估结果为："
            f"accuracy={metrics.get('accuracy', '待训练')}，"
            f"precision={metrics.get('precision', '待训练')}，"
            f"recall={metrics.get('recall', '待训练')}，"
            f"f1-score={metrics.get('f1_score', '待训练')}。"
            "由于 demo 数据仅用于演示，正式提交时应替换为自行收集的数据。"
        )
