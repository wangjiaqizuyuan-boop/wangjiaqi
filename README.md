# 大学生学习规划与课程任务管理 AI 智能体 Web 系统

## 1. 项目简介

本项目是一个前后端分离的课程项目演示系统，面向大学生学习任务管理场景，模拟“AI 学习规划智能体”完成数据上传、数据预处理、模型训练、逾期风险预测、学习计划生成、智能建议输出和结果可视化。

注意：`backend/data/learning_tasks_demo.csv` 是 demo 示例数据，仅用于系统演示，不代表真实调研数据。正式提交课程作业时，应替换为自行收集的数据，并在报告中说明数据来源。

## 2. 项目背景

大学生常同时面对课程作业、实验报告、课程项目、论文写作和期末复习。传统待办工具只能记录任务，无法判断任务逾期风险，也难以根据每日可用时间生成学习计划。本系统将任务解析、风险评估、学习规划和建议生成封装为多个智能体模块，使系统具备感知、分析、决策和反馈能力。

## 3. 技术栈

后端：

- Python 3.10+
- FastAPI
- Uvicorn
- Pandas
- NumPy
- Scikit-learn
- Matplotlib

前端：

- React
- Vite
- CSS

## 4. 项目结构

```text
student_learning_ai_agent_web/
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   ├── README_backend.md
│   ├── data/
│   ├── agents/
│   ├── models/
│   ├── utils/
│   └── outputs/
├── frontend/
│   ├── package.json
│   ├── index.html
│   ├── vite.config.js
│   └── src/
├── README.md
└── report_outline.md
```

## 5. 后端运行方法

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

后端默认地址：

```text
http://localhost:8000
```

## 6. 前端运行方法

```bash
cd frontend
npm install
npm run dev
```

前端默认地址：

```text
http://localhost:5173
```

## 7. 数据字段说明

| 字段 | 说明 |
| --- | --- |
| student_id | 学生编号 |
| course_name | 课程名称 |
| task_name | 任务名称 |
| deadline | 截止日期 |
| estimated_hours | 预计耗时 |
| difficulty_level | 难度，可取低、中、高 |
| completion_rate | 完成率，范围 0-100 |
| daily_available_hours | 每日可用学习时间 |
| task_type | 任务类型，如作业、实验、复习、项目、论文 |
| actual_finished | 是否完成，0 或 1 |
| overdue_risk | 逾期风险标签，0 或 1 |

## 8. 机器学习模型说明

系统使用 RandomForestClassifier 预测 `overdue_risk`。特征包括：

- estimated_hours
- difficulty_level_encoded
- completion_rate
- daily_available_hours
- days_remaining
- task_type_encoded

模型训练后输出 accuracy、precision、recall、f1-score 和 classification report，并保存预测结果到：

```text
backend/outputs/predictions/prediction_results.csv
```

## 9. 智能体模块说明

- TaskParserAgent：读取 CSV 或用户输入数据，检查字段完整性，提示缺失字段。
- PlannerAgent：根据截止日期、预计耗时、完成度和每日可用时间生成每日计划。
- RiskEvaluatorAgent：结合规则评分和机器学习模型预测逾期风险。
- AdviceAgent：根据风险等级输出优先级、时间分配、复习策略和任务拆解建议。
- ReportAgent：生成课程报告可扩展使用的项目说明文字。

## 10. 可视化说明

后端会生成 5 张图表并通过静态文件接口提供给前端展示：

- 各课程任务数量柱状图
- 任务完成率分布图
- 不同课程学习压力图
- 逾期风险分布图
- 每日学习时间需求图

图表保存目录：

```text
backend/outputs/charts/
```

## 11. 项目亮点

- 使用前后端分离结构，适合正式课程答辩演示。
- 完整体现“数据收集与准备 → 数据预处理 → 模型选择 → 模型训练 → 模型评估 → 结果可视化”流程。
- 不是普通聊天机器人，而是由多个智能体协同完成学习规划任务。
- 不强制依赖外部 API，建议生成使用规则模板，同时预留 LLM 提示词模板。
- 支持 demo 数据加载和 CSV 上传，便于替换为真实采集数据。

## 12. 课程报告写作建议

报告可以围绕项目背景、需求分析、智能体设计、数据准备、预处理方法、模型选择理由、训练过程、评估结果、功能实现、图表展示、应用价值和总结展望展开。建议在报告中加入前端页面截图、预测结果表、模型指标截图和五张可视化图表。

## 13. 注意事项

- demo 数据仅用于演示，正式提交应替换为自行收集的数据。
- 不要将 demo 数据描述为真实调研数据。
- 如果真实数据量较小，模型评估指标可能不稳定，需要在报告中说明。
- 后端已开启 CORS，前端可直接调用本地 FastAPI 接口。
