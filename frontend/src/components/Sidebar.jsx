const navItems = [
  ['dashboard', '项目首页'],
  ['upload', '数据上传'],
  ['preview', '数据预览'],
  ['training', '模型训练'],
  ['risk', '风险预测'],
  ['plan', '学习计划'],
  ['advice', '智能建议'],
  ['charts', '结果可视化'],
  ['process', '项目流程']
]

export default function Sidebar({ active, setActive }) {
  return (
    <aside className="sidebar">
      <div className="brand">Learning AI</div>
      <nav>
        {navItems.map(([key, label]) => (
          <button
            key={key}
            className={active === key ? 'nav-item active' : 'nav-item'}
            onClick={() => setActive(key)}
          >
            {label}
          </button>
        ))}
      </nav>
    </aside>
  )
}
