import { useEffect, useMemo, useState } from 'react'
import {
  fetchCharts,
  fetchDemoData,
  fetchRiskResults,
  generateAdvice,
  generatePlan,
  trainModel,
  uploadCsv
} from './api/api.js'
import Header from './components/Header.jsx'
import Sidebar from './components/Sidebar.jsx'
import DataUpload from './components/DataUpload.jsx'
import DataPreview from './components/DataPreview.jsx'
import ModelTraining from './components/ModelTraining.jsx'
import RiskDashboard from './components/RiskDashboard.jsx'
import PlanGenerator from './components/PlanGenerator.jsx'
import AdvicePanel from './components/AdvicePanel.jsx'
import ChartGallery from './components/ChartGallery.jsx'
import ProcessFlow from './components/ProcessFlow.jsx'

const defaultTask = {
  course_name: '机器学习',
  task_name: '模型评估实验',
  deadline: '2026-06-27',
  estimated_hours: 10,
  completion_rate: 40,
  daily_available_hours: 2,
  difficulty_level: '高',
  task_type: '实验'
}

export default function App() {
  const [active, setActive] = useState('dashboard')
  const [data, setData] = useState([])
  const [risks, setRisks] = useState([])
  const [charts, setCharts] = useState([])
  const [trainingResult, setTrainingResult] = useState(null)
  const [task, setTask] = useState(defaultTask)
  const [plan, setPlan] = useState(null)
  const [advice, setAdvice] = useState(null)
  const [message, setMessage] = useState('')
  const [loading, setLoading] = useState(false)

  const stats = useMemo(() => {
    const highRiskCount = risks.filter((item) => item.risk_level === '高风险').length
    const avgCompletion = data.length
      ? (data.reduce((sum, item) => sum + Number(item.completion_rate || 0), 0) / data.length).toFixed(1)
      : 0
    const courseCount = new Set(data.map((item) => item.course_name)).size
    return { total: data.length, highRiskCount, avgCompletion, courseCount }
  }, [data, risks])

  async function loadDemo() {
    setLoading(true)
    try {
      const result = await fetchDemoData()
      setData(result.data)
      const riskResult = await fetchRiskResults()
      setRisks(riskResult.risk_results)
      setMessage(result.message)
    } catch (error) {
      setMessage(error.message)
    } finally {
      setLoading(false)
    }
  }

  async function handleUpload(file) {
    if (!file) return
    setLoading(true)
    try {
      const result = await uploadCsv(file)
      setData(result.data)
      const riskResult = await fetchRiskResults()
      setRisks(riskResult.risk_results)
      setMessage(result.message)
      setActive('preview')
    } catch (error) {
      setMessage(error.message)
    } finally {
      setLoading(false)
    }
  }

  async function handleTrain() {
    setLoading(true)
    try {
      const result = await trainModel()
      setTrainingResult(result)
      setRisks(result.risk_results)
      setMessage(result.message)
      setActive('training')
    } catch (error) {
      setMessage(error.message)
    } finally {
      setLoading(false)
    }
  }

  async function handleCharts() {
    try {
      const result = await fetchCharts()
      setCharts(result.charts)
      setMessage(result.message)
    } catch (error) {
      setMessage(error.message)
    }
  }

  async function handlePlan() {
    try {
      const result = await generatePlan(task)
      setPlan(result)
      setActive('plan')
    } catch (error) {
      setMessage(error.message)
    }
  }

  async function handleAdvice() {
    try {
      const result = await generateAdvice(task)
      setAdvice(result)
      setActive('advice')
    } catch (error) {
      setMessage(error.message)
    }
  }

  useEffect(() => {
    loadDemo()
    handleCharts()
  }, [])

  return (
    <div className="app-shell">
      <Sidebar active={active} setActive={setActive} />
      <main className="main">
        <Header />

        {active === 'dashboard' && (
          <section className="panel dashboard">
            <div className="section-title">
              <p>Dashboard</p>
              <h2>项目首页</h2>
            </div>
            <div className="metric-grid">
              <div className="metric-card"><span>总任务数</span><strong>{stats.total}</strong></div>
              <div className="metric-card"><span>高风险任务数</span><strong>{stats.highRiskCount}</strong></div>
              <div className="metric-card"><span>平均完成率</span><strong>{stats.avgCompletion}%</strong></div>
              <div className="metric-card"><span>涉及课程数</span><strong>{stats.courseCount}</strong></div>
            </div>
            <div className="hero-panel">
              <h3>智能体工作方式</h3>
              <p>系统先感知课程任务数据，再完成清洗编码、风险预测、计划生成和建议反馈，适合课程答辩现场展示完整 AI 项目流程。</p>
            </div>
          </section>
        )}

        {active === 'upload' && <DataUpload onLoadDemo={loadDemo} onUpload={handleUpload} loading={loading} message={message} />}
        {active === 'preview' && <DataPreview data={data} />}
        {active === 'training' && <ModelTraining onTrain={handleTrain} trainingResult={trainingResult} loading={loading} />}
        {active === 'risk' && <RiskDashboard risks={risks} />}
        {active === 'plan' && <PlanGenerator task={task} setTask={setTask} onGenerate={handlePlan} plan={plan} />}
        {active === 'advice' && <AdvicePanel onGenerate={handleAdvice} advice={advice} />}
        {active === 'charts' && <ChartGallery charts={charts} onLoadCharts={handleCharts} />}
        {active === 'process' && <ProcessFlow />}
      </main>
    </div>
  )
}
