import { useState } from 'react'
import type { InterruptEvent } from '../types'

interface ReportPreviewProps {
  event: InterruptEvent
  onResume: (action: string, feedback: string) => void
}

const ReportPreview = ({ event, onResume }: ReportPreviewProps) => {
  const [feedback, setFeedback] = useState('')

  return (
    <div style={styles.overlay}>
      <div style={styles.panel}>
        <div style={styles.header}>
          <h3 style={styles.title}>📑 报表预览确认</h3>
          <span style={styles.badge}>需要您确认</span>
        </div>

        <div style={styles.content}>
          <div style={styles.previewArea}>
            {event.report_file_path ? (
              <div style={styles.fileInfo}>
                <div style={styles.fileIcon}>📊</div>
                <div>
                  <div style={styles.fileName}>
                    {event.report_file_path.split('/').pop() || 'report.pptx'}
                  </div>
                  <div style={styles.fileDesc}>PPT 报表文件已生成，可下载后预览</div>
                </div>
                <a
                  href={`/api/v1/files/preview/${event.report_file_path.split('/').pop()}`}
                  target="_blank"
                  rel="noopener noreferrer"
                  style={styles.downloadBtn}
                >
                  下载预览
                </a>
              </div>
            ) : (
              <div style={styles.noFile}>暂无报表文件</div>
            )}
          </div>

          <div style={styles.section}>
            <h4 style={styles.sectionTitle}>修改意见（可选）</h4>
            <textarea
              value={feedback}
              onChange={(e) => setFeedback(e.target.value)}
              style={styles.textarea}
              placeholder="如需修改报表样式或内容，请在此说明..."
              rows={3}
            />
          </div>
        </div>

        <div style={styles.actions}>
          <button
            onClick={() => onResume('back_to_analysis', feedback)}
            style={{ ...styles.btn, ...styles.btnSecondary }}
          >
            返回修改数据
          </button>
          <button
            onClick={() => onResume('regenerate', feedback)}
            style={{ ...styles.btn, ...styles.btnWarning }}
          >
            重新生成
          </button>
          <button
            onClick={() => onResume('confirm', '')}
            style={{ ...styles.btn, ...styles.btnPrimary }}
          >
            确认，进入转发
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
    width: '600px',
    maxHeight: '80vh',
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
  previewArea: {
    marginBottom: '20px',
  },
  fileInfo: {
    display: 'flex',
    alignItems: 'center',
    gap: '16px',
    padding: '20px',
    background: '#f9fafb',
    borderRadius: '8px',
    border: '1px solid #e5e7eb',
  },
  fileIcon: {
    fontSize: '40px',
  },
  fileName: {
    fontSize: '15px',
    fontWeight: 600,
    color: '#1a1a2e',
    marginBottom: '4px',
  },
  fileDesc: {
    fontSize: '13px',
    color: '#6b7280',
  },
  downloadBtn: {
    marginLeft: 'auto',
    padding: '8px 16px',
    background: '#2563eb',
    color: 'white',
    borderRadius: '6px',
    fontSize: '13px',
    textDecoration: 'none',
    fontWeight: 500,
  },
  noFile: {
    padding: '40px',
    textAlign: 'center',
    color: '#9ca3af',
    fontSize: '14px',
  },
  section: {
    marginBottom: '0',
  },
  sectionTitle: {
    fontSize: '14px',
    fontWeight: 600,
    color: '#374151',
    marginBottom: '8px',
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

export default ReportPreview
