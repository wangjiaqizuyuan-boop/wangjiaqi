export default function DataPreview({ data }) {
  const columns = data?.length ? Object.keys(data[0]) : []
  return (
    <section className="panel">
      <div className="section-title">
        <p>Data Preview</p>
        <h2>数据预览</h2>
      </div>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>{columns.map((column) => <th key={column}>{column}</th>)}</tr>
          </thead>
          <tbody>
            {data?.map((row, index) => (
              <tr key={`${row.student_id}-${row.task_name}-${index}`}>
                {columns.map((column) => <td key={column}>{String(row[column])}</td>)}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  )
}
