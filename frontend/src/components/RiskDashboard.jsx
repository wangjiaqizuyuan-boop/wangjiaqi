function riskClass(level) {
  if (level === '高风险') return 'risk high'
  if (level === '中风险') return 'risk medium'
  return 'risk low'
}

export default function RiskDashboard({ risks }) {
  return (
    <section className="panel">
      <div className="section-title">
        <p>Risk Prediction</p>
        <h2>风险预测</h2>
      </div>
      <div className="risk-list">
        {risks?.map((item, index) => (
          <div className="risk-row" key={`${item.task_name}-${index}`}>
            <div>
              <strong>{item.course_name}</strong>
              <span>{item.task_name}</span>
            </div>
            <div className="risk-meta">
              <span>剩余 {item.days_remaining} 天</span>
              <span>{item.remaining_hours} 小时</span>
              <span>{item.priority}</span>
              <b className={riskClass(item.risk_level)}>{item.risk_level}</b>
            </div>
          </div>
        ))}
      </div>
    </section>
  )
}
