import { useState, useEffect, useRef } from 'react'
import apiClient from '../api/client'
import type { Template } from '../types'

const Templates = () => {
  const [templates, setTemplates] = useState<Template[]>([])
  const [loading, setLoading] = useState(true)
  const [uploading, setUploading] = useState(false)
  const fileInputRef = useRef<HTMLInputElement>(null)

  useEffect(() => {
    loadTemplates()
  }, [])

  const loadTemplates = async () => {
    try {
      const { data } = await apiClient.get('/templates')
      setTemplates(data.items || [])
    } catch (err) {
      console.error('加载模板失败', err)
    } finally {
      setLoading(false)
    }
  }

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return

    setUploading(true)
    try {
      const formData = new FormData()
      formData.append('file', file)
      formData.append('name', file.name.replace('.pptx', ''))
      await apiClient.post('/templates/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      await loadTemplates()
    } catch (err) {
      console.error('上传模板失败', err)
    } finally {
      setUploading(false)
      if (fileInputRef.current) fileInputRef.current.value = ''
    }
  }

  const handleSetDefault = async (uuid: string) => {
    try {
      await apiClient.put(`/templates/${uuid}/default`)
      await loadTemplates()
    } catch (err) {
      console.error('设置默认模板失败', err)
    }
  }

  const handleDelete = async (uuid: string) => {
    if (!confirm('确定删除此模板吗？')) return
    try {
      await apiClient.delete(`/templates/${uuid}`)
      await loadTemplates()
    } catch (err) {
      console.error('删除模板失败', err)
    }
  }

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <h2 style={styles.title}>模板管理</h2>
        <div>
          <input
            ref={fileInputRef}
            type="file"
            accept=".pptx"
            onChange={handleUpload}
            style={{ display: 'none' }}
          />
          <button
            onClick={() => fileInputRef.current?.click()}
            style={styles.uploadBtn}
            disabled={uploading}
          >
            {uploading ? '上传中...' : '+ 上传PPT模板'}
          </button>
        </div>
      </div>

      <p style={styles.desc}>上传 .pptx 模板文件，系统将自动解析版式和主题，生成报表时可选择使用。</p>

      {loading ? (
        <div style={styles.loading}>加载中...</div>
      ) : templates.length === 0 ? (
        <div style={styles.empty}>
          <div style={styles.emptyIcon}>📝</div>
          <p style={styles.emptyText}>暂无模板</p>
          <p style={styles.emptyDesc}>上传PPT模板后，生成报表时可自动套用样式</p>
        </div>
      ) : (
        <div style={styles.grid}>
          {templates.map((tpl) => (
            <div key={tpl.template_uuid} style={styles.card}>
              <div style={styles.cardHeader}>
                <span style={styles.cardIcon}>📑</span>
                {tpl.is_default && (
                  <span style={styles.defaultBadge}>默认</span>
                )}
              </div>
              <h3 style={styles.cardTitle}>{tpl.name}</h3>
              <p style={styles.cardDesc}>{tpl.description || '暂无描述'}</p>
              <div style={styles.cardMeta}>
                <span>📄 {tpl.slide_count} 页</span>
                {tpl.theme_color && (
                  <span style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                    <span style={{ ...styles.colorDot, background: tpl.theme_color }}></span>
                    主题色
                  </span>
                )}
              </div>
              <div style={styles.cardFooter}>
                <span style={styles.date}>{new Date(tpl.created_at).toLocaleDateString()}</span>
                <div style={styles.actions}>
                  {!tpl.is_default && (
                    <button
                      onClick={() => handleSetDefault(tpl.template_uuid)}
                      style={styles.defaultBtn}
                    >
                      设为默认
                    </button>
                  )}
                  <button
                    onClick={() => handleDelete(tpl.template_uuid)}
                    style={styles.deleteBtn}
                  >
                    删除
                  </button>
                </div>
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
    marginBottom: '8px',
  },
  title: {
    fontSize: '22px',
    fontWeight: 700,
    margin: 0,
  },
  desc: {
    fontSize: '14px',
    color: '#6b7280',
    marginBottom: '24px',
  },
  uploadBtn: {
    padding: '10px 20px',
    background: '#2563eb',
    color: 'white',
    border: 'none',
    borderRadius: '8px',
    fontSize: '14px',
    fontWeight: 500,
    cursor: 'pointer',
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
  defaultBadge: {
    fontSize: '12px',
    padding: '4px 10px',
    background: '#dbeafe',
    color: '#2563eb',
    borderRadius: '12px',
    fontWeight: 600,
  },
  cardTitle: {
    fontSize: '16px',
    fontWeight: 600,
    margin: '0 0 8px',
    color: '#1a1a2e',
  },
  cardDesc: {
    fontSize: '13px',
    color: '#6b7280',
    flex: 1,
    marginBottom: '12px',
  },
  cardMeta: {
    display: 'flex',
    gap: '16px',
    fontSize: '12px',
    color: '#9ca3af',
    marginBottom: '12px',
    alignItems: 'center',
  },
  colorDot: {
    width: '12px',
    height: '12px',
    borderRadius: '50%',
    border: '1px solid #e5e7eb',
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
  actions: {
    display: 'flex',
    gap: '8px',
  },
  defaultBtn: {
    padding: '6px 12px',
    background: '#f3f4f6',
    color: '#374151',
    border: 'none',
    borderRadius: '6px',
    fontSize: '12px',
    cursor: 'pointer',
  },
  deleteBtn: {
    padding: '6px 12px',
    background: '#fef2f2',
    color: '#ef4444',
    border: 'none',
    borderRadius: '6px',
    fontSize: '12px',
    cursor: 'pointer',
  },
}

export default Templates
