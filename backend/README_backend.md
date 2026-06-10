# 后端说明

本后端基于 FastAPI 实现，为 React 前端提供课程任务数据、模型训练、风险预测、学习计划、智能建议和图表访问接口。

## 运行命令

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

## API 列表

- `GET /`：返回项目基本信息。
- `GET /api/demo-data`：加载 demo 示例数据。
- `POST /api/upload-csv`：上传 CSV 并返回数据预览。
- `POST /api/train-model`：训练逾期风险预测模型，返回评估指标和预测结果。
- `GET /api/charts`：生成并返回 5 张图表 URL。
- `POST /api/generate-plan`：根据单条任务生成每日学习计划。
- `POST /api/generate-advice`：根据任务风险等级生成学习建议。
- `GET /api/risk-results`：返回当前任务的风险评估结果。

## 数据声明

`data/learning_tasks_demo.csv` 仅用于系统演示，不代表真实调研数据。正式提交时应替换为自行收集的数据。
