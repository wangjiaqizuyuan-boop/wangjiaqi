export default function DataUpload({ onLoadDemo, onUpload, loading, message }) {
  return (
    <section className="panel">
      <div className="section-title">
        <p>Data Input</p>
        <h2>数据上传</h2>
      </div>
      <div className="upload-grid">
        <div className="upload-box">
          <h3>加载 demo 数据</h3>
          <p>内置 25 条演示任务，适合课程答辩时快速展示完整流程。</p>
          <button className="primary-btn" onClick={onLoadDemo} disabled={loading}>
            加载 demo 数据
          </button>
        </div>
        <label className="upload-box file-box">
          <h3>上传 CSV 文件</h3>
          <p>字段需与 data_template.csv 保持一致，上传后会返回数据预览。</p>
          <input type="file" accept=".csv" onChange={(event) => onUpload(event.target.files?.[0])} />
          <span className="secondary-btn">选择 CSV</span>
        </label>
      </div>
      {message && <div className="message">{message}</div>}
      <p className="note">demo 数据仅用于系统演示，不代表真实调研数据；正式提交时应替换为自行收集的数据。</p>
    </section>
  )
}
