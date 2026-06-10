export default function PlanGenerator({ task, setTask, onGenerate, plan }) {
  const update = (key, value) => setTask({ ...task, [key]: value })
  return (
    <section className="panel">
      <div className="section-title">
        <p>Plan Agent</p>
        <h2>学习计划</h2>
      </div>
      <div className="form-grid">
        <input value={task.course_name} onChange={(e) => update('course_name', e.target.value)} placeholder="课程名称" />
        <input value={task.task_name} onChange={(e) => update('task_name', e.target.value)} placeholder="任务名称" />
        <input type="date" value={task.deadline} onChange={(e) => update('deadline', e.target.value)} />
        <input type="number" value={task.estimated_hours} onChange={(e) => update('estimated_hours', Number(e.target.value))} placeholder="预计耗时" />
        <input type="number" value={task.completion_rate} onChange={(e) => update('completion_rate', Number(e.target.value))} placeholder="完成度" />
        <input type="number" value={task.daily_available_hours} onChange={(e) => update('daily_available_hours', Number(e.target.value))} placeholder="每日可用时间" />
        <select value={task.difficulty_level} onChange={(e) => update('difficulty_level', e.target.value)}>
          <option>低</option>
          <option>中</option>
          <option>高</option>
        </select>
        <select value={task.task_type} onChange={(e) => update('task_type', e.target.value)}>
          <option>作业</option>
          <option>实验</option>
          <option>复习</option>
          <option>项目</option>
          <option>论文</option>
        </select>
      </div>
      <button className="primary-btn" onClick={onGenerate}>生成每日学习计划</button>
      {plan && (
        <div className="result-box">
          <h3>{plan.strategy} · {plan.risk_level} · {plan.priority}</h3>
          <p>{plan.plan_summary}</p>
          <div className="table-wrap small">
            <table>
              <thead>
                <tr><th>日期</th><th>计划小时</th><th>学习重点</th></tr>
              </thead>
              <tbody>
                {plan.daily_plan.map((item) => (
                  <tr key={item.date}>
                    <td>{item.date}</td>
                    <td>{item.planned_hours}</td>
                    <td>{item.focus}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </section>
  )
}
