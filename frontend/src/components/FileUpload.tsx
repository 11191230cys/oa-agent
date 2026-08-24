import { useRef, useState } from 'react'
import apiClient from '../api/client'

interface FileUploadProps {
  onUploaded: (fileUuid: string) => void
  uploadedCount: number
}

const FileUpload = ({ onUploaded, uploadedCount }: FileUploadProps) => {
  const fileInputRef = useRef<HTMLInputElement>(null)
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState('')

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return

    setUploading(true)
    setError('')

    try {
      const formData = new FormData()
      formData.append('file', file)
      const { data } = await apiClient.post('/files/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      onUploaded(data.file_uuid)
    } catch (err: any) {
      setError(err.response?.data?.error?.message || '上传失败')
    } finally {
      setUploading(false)
      if (fileInputRef.current) {
        fileInputRef.current.value = ''
      }
    }
  }

  return (
    <div style={styles.container}>
      <input
        ref={fileInputRef}
        type="file"
        accept=".csv,.xlsx,.xls"
        onChange={handleFileChange}
        style={{ display: 'none' }}
      />
      <button
        onClick={() => fileInputRef.current?.click()}
        style={styles.uploadBtn}
        disabled={uploading}
      >
        {uploading ? '上传中...' : '📎 上传数据文件'}
      </button>
      {uploadedCount > 0 && (
        <span style={styles.count}>已上传 {uploadedCount} 个文件</span>
      )}
      {error && <span style={styles.error}>{error}</span>}
    </div>
  )
}

const styles: Record<string, React.CSSProperties> = {
  container: {
    display: 'flex',
    alignItems: 'center',
    gap: '12px',
  },
  uploadBtn: {
    padding: '8px 16px',
    background: '#f3f4f6',
    border: '1px solid #d1d5db',
    borderRadius: '6px',
    fontSize: '13px',
    cursor: 'pointer',
    color: '#374151',
  },
  count: {
    fontSize: '13px',
    color: '#10b981',
  },
  error: {
    fontSize: '13px',
    color: '#ef4444',
  },
}

export default FileUpload
