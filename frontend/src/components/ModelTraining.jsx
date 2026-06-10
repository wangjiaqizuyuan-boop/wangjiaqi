export default function ModelTraining({ onTrain, trainingResult, loading }) {
  const metrics = trainingResult?.metrics
  return (
    <section className="panel">
      <div className="section-title">
        <p>Model Training</p>
        <h2>模型训练</h2>
      </div>
      <div className="split">
        <div>
          <p>模型使用 RandomForestClassifier，特征包括预计耗时、难度编码、完成率、每日可用时间、剩余天数和任务类型编码。</p>
          <button className="primary-btn" onClick={onTrain} disabled={loading}>
            {loading ? '训练中...' : '开始训练模型'}
          </button>
        </div>
        <div className="metric-grid compact">
          {['accuracy', 'precision', 'recall', 'f1_score'].map((key) => (
            <div className="metric-card" key={key}>
              <span>{key}</span>
              <strong>{metrics ? metrics[key] : '--'}</strong>
            </div>
          ))}
        </div>
      </div>
      {metrics?.warning && <div className="message warning">{metrics.warning}</div>}
      {trainingResult?.prediction_results && (
        <div className="table-wrap small">
          <table>
            <thead>
              <tr>
                <th>课程</th>
                <th>任务</th>
                <th>预测风险</th>
                <th>风险概率</th>
              </tr>
            </thead>
            <tbody>
              {trainingResult.prediction_results.slice(0, 10).map((row, index) => (
                <tr key={index}>
                  <td>{row.course_name}</td>
                  <td>{row.task_name}</td>
                  <td>{row.predicted_overdue_risk === 1 ? '高风险' : '低风险'}</td>
                  <td>{Number(row.risk_probability).toFixed(3)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  )
}
