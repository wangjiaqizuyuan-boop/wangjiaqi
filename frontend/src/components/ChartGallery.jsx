export default function ChartGallery({ charts, onLoadCharts }) {
  return (
    <section className="panel">
      <div className="section-title">
        <p>Visualization</p>
        <h2>结果可视化</h2>
      </div>
      <button className="primary-btn" onClick={onLoadCharts}>生成并刷新图表</button>
      <div className="chart-grid">
        {charts?.map((chart) => (
          <figure key={chart.key} className="chart-card">
            <img src={`${chart.url}?t=${Date.now()}`} alt={chart.title} />
            <figcaption>{chart.title}</figcaption>
          </figure>
        ))}
      </div>
    </section>
  )
}
