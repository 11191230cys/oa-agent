import { useState, useEffect } from 'react'
import apiClient from '../api/client'
import type { Report } from '../types'

const History = () => {
  const [reports, setReports] = useState<Report[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadReports()
  }, [])

  const loadReports = async () => {
    try {
      const { data } = await apiClient.get('/reports')
      setReports(data.items || [])
    } catch (err) {
      console.error('加载报表历史失败', err)
    } finally {
      setLoading(false)
    }
  }

  const handleDownload = (reportUuid: string) => {
    window.open(`/api/v1/reports/${reportUuid}/download`, '_blank')
  }

  const formatSize = (bytes: number) => {
    if (bytes < 1024) return bytes + ' B'
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
  }

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <h2 style={styles.title}>报表历史</h2>
        <span style={styles.count}>共 {reports.length} 份报表</span>
      </div>

      {loading ? (
        <div style={styles.loading}>加载中...</div>
      ) : reports.length === 0 ? (
        <div style={styles.empty}>
          <div style={styles.emptyIcon}>📊</div>
          <p style={styles.emptyText}>暂无生成的报表</p>
          <p style={styles.emptyDesc}>在对话工作台中生成报表后会显示在这里</p>
        </div>
      ) : (
        <div style={styles.grid}>
          {reports.map((report) => (
            <div key={report.report_uuid} style={styles.card}>
              <div style={styles.cardHeader}>
                <span style={styles.cardIcon}>📑</span>
                <span style={styles.cardStatus}>{report.status}</span>
              </div>
              <h3 style={styles.cardTitle}>{report.title}</h3>
              <p style={styles.cardSummary}>{report.analysis_summary || '暂无摘要'}</p>
              <div style={styles.cardMeta}>
                <span>📄 {report.slide_count} 页</span>
                <span>📦 {formatSize(report.file_size)}</span>
              </div>
              <div style={styles.cardFooter}>
                <span style={styles.date}>{new Date(report.created_at).toLocaleDateString()}</span>
                <button
                  onClick={() => handleDownload(report.report_uuid)}
                  style={styles.downloadBtn}
                >
                  下载
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

const styles: Record<string, React.CSSProperties> = {
  container: {
    padding: '24px',
    height: '100%',
    overflowY: 'auto',
  },
  header: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: '24px',
  },
  title: {
    fontSize: '22px',
    fontWeight: 700,
    margin: 0,
  },
  count: {
    fontSize: '14px',
    color: '#6b7280',
  },
  loading: {
    textAlign: 'center',
    padding: '60px',
    color: '#6b7280',
  },
  empty: {
    textAlign: 'center',
    padding: '80px 20px',
  },
  emptyIcon: {
    fontSize: '64px',
    marginBottom: '16px',
  },
  emptyText: {
    fontSize: '18px',
    fontWeight: 600,
    color: '#374151',
    marginBottom: '8px',
  },
  emptyDesc: {
    fontSize: '14px',
    color: '#9ca3af',
  },
  grid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))',
    gap: '20px',
  },
  card: {
    background: 'white',
    borderRadius: '12px',
    padding: '20px',
    border: '1px solid #e5e7eb',
    display: 'flex',
    flexDirection: 'column',
  },
  cardHeader: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: '12px',
  },
  cardIcon: {
    fontSize: '32px',
  },
  cardStatus: {
    fontSize: '12px',
    padding: '4px 10px',
    background: '#dcfce7',
    color: '#16a34a',
    borderRadius: '12px',
    fontWeight: 500,
  },
  cardTitle: {
    fontSize: '16px',
    fontWeight: 600,
    margin: '0 0 8px',
    color: '#1a1a2e',
  },
  cardSummary: {
    fontSize: '13px',
    color: '#6b7280',
    lineHeight: 1.5,
    flex: 1,
    marginBottom: '12px',
    display: '-webkit-box',
    WebkitLineClamp: 2,
    WebkitBoxOrient: 'vertical',
    overflow: 'hidden',
  },
  cardMeta: {
    display: 'flex',
    gap: '16px',
    fontSize: '12px',
    color: '#9ca3af',
    marginBottom: '12px',
  },
  cardFooter: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingTop: '12px',
    borderTop: '1px solid #f3f4f6',
  },
  date: {
    fontSize: '12px',
    color: '#9ca3af',
  },
  downloadBtn: {
    padding: '6px 14px',
    background: '#2563eb',
    color: 'white',
    border: 'none',
    borderRadius: '6px',
    fontSize: '13px',
    cursor: 'pointer',
    fontWeight: 500,
  },
}

export default History
