export default function AdvicePanel({ onGenerate, advice }) {
  return (
    <section className="panel">
      <div className="section-title">
        <p>Advice Agent</p>
        <h2>智能建议</h2>
      </div>
      <p>根据当前学习计划表单中的任务信息，生成风险等级、优先级、时间分配策略、复习策略和任务拆解建议。</p>
      <button className="primary-btn" onClick={onGenerate}>生成智能建议</button>
      {advice && (
        <div className="advice-grid">
          <div><span>风险等级</span><strong>{advice.risk_level}</strong></div>
          <div><span>优先级</span><strong>{advice.priority}</strong></div>
          <div><span>学习建议</span><p>{advice.advice}</p></div>
          <div><span>时间分配</span><p>{advice.time_strategy}</p></div>
          <div><span>复习策略</span><p>{advice.review_strategy}</p></div>
          <div><span>任务拆解</span><p>{advice.breakdown_strategy}</p></div>
        </div>
      )}
    </section>
  )
}
