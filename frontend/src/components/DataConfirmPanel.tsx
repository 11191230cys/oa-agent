import { useState } from 'react'
import type { InterruptEvent } from '../types'

interface DataConfirmPanelProps {
  event: InterruptEvent
  onResume: (action: string, feedback: string) => void
}

const DataConfirmPanel = ({ event, onResume }: DataConfirmPanelProps) => {
  const [feedback, setFeedback] = useState('')
  const analysis = event.analysis_result || {}

  return (
    <div style={styles.overlay}>
      <div style={styles.panel}>
        <div style={styles.header}>
          <h3 style={styles.title}>📊 数据确认</h3>
          <span style={styles.badge}>需要您确认</span>
        </div>

        <div style={styles.content}>
          <div style={styles.section}>
            <h4 style={styles.sectionTitle}>分析摘要</h4>
            <p style={styles.text}>{analysis.summary || '暂无摘要'}</p>
          </div>

          {analysis.key_findings?.length > 0 && (
            <div style={styles.section}>
              <h4 style={styles.sectionTitle}>关键发现</h4>
              <ul style={styles.list}>
                {analysis.key_findings.map((f: string, i: number) => (
                  <li key={i} style={styles.listItem}>{f}</li>
                ))}
              </ul>
            </div>
          )}

          {event.data_preview && (
            <div style={styles.section}>
              <h4 style={styles.sectionTitle}>数据预览（前5行）</h4>
              <div style={styles.tableWrap}>
                <table style={styles.table}>
                  <thead>
                    <tr>
                      {event.data_preview.columns?.map((col: string, i: number) => (
                        <th key={i} style={styles.th}>{col}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {event.data_preview.rows?.map((row: any[], i: number) => (
                      <tr key={i}>
                        {row.map((cell, j) => (
                          <td key={j} style={styles.td}>{String(cell)}</td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          <div style={styles.section}>
            <h4 style={styles.sectionTitle}>修改意见（可选）</h4>
            <textarea
              value={feedback}
              onChange={(e) => setFeedback(e.target.value)}
              style={styles.textarea}
              placeholder="如需修改分析条件，请在此说明..."
              rows={3}
            />
          </div>
        </div>

        <div style={styles.actions}>
          <button
            onClick={() => onResume('change_data', feedback)}
            style={{ ...styles.btn, ...styles.btnSecondary }}
          >
            更换数据源
          </button>
          <button
            onClick={() => onResume('reanalyze', feedback)}
            style={{ ...styles.btn, ...styles.btnWarning }}
          >
            重新分析
          </button>
          <button
            onClick={() => onResume('confirm', '')}
            style={{ ...styles.btn, ...styles.btnPrimary }}
          >
            确认无误，生成报表
          </button>
        </div>
      </div>
    </div>
  )
}

const styles: Record<string, React.CSSProperties> = {
  overlay: {
    position: 'fixed',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    background: 'rgba(0,0,0,0.5)',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    zIndex: 1000,
  },
  panel: {
    background: 'white',
    borderRadius: '12px',
    width: '700px',
    maxHeight: '85vh',
    display: 'flex',
    flexDirection: 'column',
    boxShadow: '0 20px 60px rgba(0,0,0,0.3)',
  },
  header: {
    padding: '20px 24px',
    borderBottom: '1px solid #e5e7eb',
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  title: {
    fontSize: '18px',
    fontWeight: 600,
    margin: 0,
  },
  badge: {
    background: '#fef3c7',
    color: '#d97706',
    padding: '4px 12px',
    borderRadius: '20px',
    fontSize: '12px',
    fontWeight: 500,
  },
  content: {
    flex: 1,
    overflowY: 'auto',
    padding: '20px 24px',
  },
  section: {
    marginBottom: '20px',
  },
  sectionTitle: {
    fontSize: '14px',
    fontWeight: 600,
    color: '#374151',
    marginBottom: '8px',
  },
  text: {
    fontSize: '14px',
    color: '#4b5563',
    lineHeight: 1.6,
  },
  list: {
    margin: 0,
    paddingLeft: '20px',
  },
  listItem: {
    fontSize: '14px',
    color: '#4b5563',
    marginBottom: '6px',
    lineHeight: 1.5,
  },
  tableWrap: {
    overflowX: 'auto',
    border: '1px solid #e5e7eb',
    borderRadius: '8px',
  },
  table: {
    width: '100%',
    borderCollapse: 'collapse',
    fontSize: '13px',
  },
  th: {
    background: '#f9fafb',
    padding: '8px 12px',
    textAlign: 'left',
    borderBottom: '1px solid #e5e7eb',
    fontWeight: 600,
    color: '#374151',
  },
  td: {
    padding: '8px 12px',
    borderBottom: '1px solid #f3f4f6',
    color: '#4b5563',
  },
  textarea: {
    width: '100%',
    padding: '10px 12px',
    border: '1px solid #d1d5db',
    borderRadius: '8px',
    fontSize: '14px',
    outline: 'none',
    resize: 'vertical',
    fontFamily: 'inherit',
  },
  actions: {
    padding: '16px 24px',
    borderTop: '1px solid #e5e7eb',
    display: 'flex',
    gap: '12px',
    justifyContent: 'flex-end',
  },
  btn: {
    padding: '10px 20px',
    border: 'none',
    borderRadius: '8px',
    fontSize: '14px',
    fontWeight: 500,
    cursor: 'pointer',
  },
  btnPrimary: {
    background: '#2563eb',
    color: 'white',
  },
  btnSecondary: {
    background: '#f3f4f6',
    color: '#374151',
  },
  btnWarning: {
    background: '#f59e0b',
    color: 'white',
  },
}

export default DataConfirmPanel
