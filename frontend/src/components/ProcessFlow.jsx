const steps = ['数据收集与准备', '数据预处理', '模型选择', '模型训练', '模型评估', '结果可视化']

export default function ProcessFlow() {
  return (
    <section className="panel">
      <div className="section-title">
        <p>AI Workflow</p>
        <h2>项目流程</h2>
      </div>
      <div className="flow">
        {steps.map((step, index) => (
          <div className="flow-step" key={step}>
            <span>{index + 1}</span>
            <strong>{step}</strong>
          </div>
        ))}
      </div>
    </section>
  )
}
