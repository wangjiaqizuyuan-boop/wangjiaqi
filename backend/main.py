from __future__ import annotations

from io import BytesIO
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel

from agents import AdviceAgent, PlannerAgent, ReportAgent, RiskEvaluatorAgent, TaskParserAgent
from models.train_model import train_model
from utils.data_loader import dataframe_to_records, ensure_directories, load_demo_data
from utils.visualization import generate_all_charts, render_chart_bytes


ensure_directories()

app = FastAPI(
    title="大学生学习规划与课程任务管理 AI 智能体",
    description="基于 FastAPI + React 的课程任务风险预测与学习规划系统",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

parser_agent = TaskParserAgent()
planner_agent = PlannerAgent()
risk_agent = RiskEvaluatorAgent()
advice_agent = AdviceAgent()
report_agent = ReportAgent()

CURRENT_DF = load_demo_data()
MODEL_BUNDLE: dict | None = None


class TaskInput(BaseModel):
    course_name: str
    task_name: str
    deadline: str
    estimated_hours: float
    completion_rate: float
    daily_available_hours: float
    difficulty_level: str = "中"
    task_type: str = "自定义"


@app.get("/")
def read_root() -> dict:
    return {
        "project": "大学生学习规划与课程任务管理 AI 智能体",
        "architecture": "FastAPI 后端 + React/Vite 前端",
        "workflow": "数据收集与准备 -> 数据预处理 -> 模型选择 -> 模型训练 -> 模型评估 -> 结果可视化",
        "note": "demo 数据仅用于演示，正式提交时应替换为自行收集的数据。",
    }


@app.get("/api/demo-data")
def get_demo_data() -> dict:
    global CURRENT_DF
    CURRENT_DF = load_demo_data()
    return {
        "message": "demo 数据加载成功",
        "parse_result": parser_agent.parse_dataframe(CURRENT_DF),
        "data": dataframe_to_records(CURRENT_DF),
    }


@app.post("/api/upload-csv")
async def upload_csv(file: UploadFile = File(...)) -> dict:
    global CURRENT_DF
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="请上传 CSV 文件。")
    try:
        content = await file.read()
        df = pd.read_csv(BytesIO(content))
        parse_result = parser_agent.parse_dataframe(df)
        if not parse_result["is_valid"]:
            raise HTTPException(status_code=400, detail=parse_result)
        CURRENT_DF = df
        return {
            "message": "CSV 上传成功",
            "parse_result": parse_result,
            "data": dataframe_to_records(CURRENT_DF.head(100)),
        }
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"CSV 读取失败：{exc}") from exc


@app.post("/api/train-model")
def train_model_api() -> dict:
    global MODEL_BUNDLE
    try:
        MODEL_BUNDLE = train_model(df=CURRENT_DF)
        prediction_df = MODEL_BUNDLE["prediction_df"]
        risk_results = risk_agent.evaluate_tasks(dataframe_to_records(CURRENT_DF), model_bundle=MODEL_BUNDLE)
        return {
            "message": "模型训练完成",
            "metrics": MODEL_BUNDLE["metrics"],
            "prediction_results": dataframe_to_records(prediction_df),
            "risk_results": risk_results,
            "prediction_file": str(MODEL_BUNDLE["prediction_path"]),
            "report_text": report_agent.generate_report_text(MODEL_BUNDLE["metrics"]),
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"模型训练失败：{exc}") from exc


@app.get("/api/charts")
def get_charts(request: Request) -> dict:
    try:
        chart_df = MODEL_BUNDLE["prediction_df"] if MODEL_BUNDLE else CURRENT_DF
        generate_all_charts(chart_df)
        base_url = str(request.base_url).rstrip("/")
        charts = [
            {
                "key": key,
                "title": title,
                "url": f"{base_url}/api/charts/{key}.png",
            }
            for key, title in [
                ("course_task_counts", "各课程任务数量柱状图"),
                ("completion_distribution", "任务完成率分布图"),
                ("course_pressure", "不同课程学习压力图"),
                ("risk_distribution", "逾期风险分布图"),
                ("daily_time_demand", "每日学习时间需求图"),
            ]
        ]
        return {"message": "图表生成成功", "charts": charts}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"图表生成失败：{exc}") from exc


@app.get("/api/charts/{chart_key}.png")
def get_chart_image(chart_key: str) -> Response:
    chart_df = MODEL_BUNDLE["prediction_df"] if MODEL_BUNDLE else CURRENT_DF
    try:
        chart_bytes = render_chart_bytes(chart_key, chart_df)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return Response(content=chart_bytes, media_type="image/png")


@app.post("/api/generate-plan")
def generate_plan(task_input: TaskInput) -> dict:
    task = parser_agent.normalize_task(task_input.dict())
    risk = risk_agent.evaluate_task(task, model_bundle=MODEL_BUNDLE)
    plan = planner_agent.generate_plan_for_task(task)
    return {
        "days_remaining": plan["days_remaining"],
        "remaining_hours": plan["remaining_hours"],
        "daily_plan": plan["daily_plan"],
        "risk_level": risk["risk_level"],
        "priority": risk["priority"],
        "plan_summary": plan["plan_summary"],
        "strategy": plan["strategy"],
    }


@app.post("/api/generate-advice")
def generate_advice(task_input: TaskInput) -> dict:
    task = parser_agent.normalize_task(task_input.dict())
    risk = risk_agent.evaluate_task(task, model_bundle=MODEL_BUNDLE)
    return advice_agent.generate_advice(task, risk["risk_level"])


@app.get("/api/risk-results")
def get_risk_results() -> dict:
    results = risk_agent.evaluate_tasks(dataframe_to_records(CURRENT_DF), model_bundle=MODEL_BUNDLE)
    return {"risk_results": results}
