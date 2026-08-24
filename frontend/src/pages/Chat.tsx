import { useState, useRef, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useChatStore } from '../stores/chat'
import { useAuthStore } from '../stores/auth'
import apiClient from '../api/client'
import FileUpload from '../components/FileUpload'
import DataConfirmPanel from '../components/DataConfirmPanel'
import ReportPreview from '../components/ReportPreview'
import type { Message, InterruptEvent } from '../types'

const Chat = () => {
  const { sessionId } = useParams()
  const navigate = useNavigate()
  const { user } = useAuthStore()
  const {
    currentSession,
    messages,
    isStreaming,
    interruptEvent,
    uploadedFiles,
    setCurrentSession,
    addMessage,
    setMessages,
    setStreaming,
    setInterrupt,
    addUploadedFile,
    clearUploadedFiles,
  } = useChatStore()

  const [input, setInput] = useState('')
  const [stageText, setStageText] = useState('')
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const eventSourceRef = useRef<EventSource | null>(null)

  useEffect(() => {
    if (sessionId && !currentSession) {
      loadSession(sessionId)
    }
  }, [sessionId])

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, stageText])

  const loadSession = async (uuid: string) => {
    try {
      const { data } = await apiClient.get(`/sessions/${uuid}`)
      setCurrentSession(data)
      setMessages(data.messages || [])
    } catch (err) {
      console.error('加载会话失败', err)
    }
  }

  const createSession = async () => {
    const { data } = await apiClient.post('/sessions', { title: input.slice(0, 30) || '新报表任务' })
    setCurrentSession(data)
    navigate(`/chat/${data.session_uuid}`)
    return data.session_uuid
  }

  const handleSend = async () => {
    if (!input.trim() || isStreaming) return

    let uuid = currentSession?.session_uuid
    if (!uuid) {
      uuid = await createSession()
    }

    const userMsg: Message = { role: 'user', content: input }
    addMessage(userMsg)
    setStreaming(true)
    setStageText('')

    try {
      const response = await fetch('/api/v1/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${localStorage.getItem('token')}`,
        },
        body: JSON.stringify({
          session_uuid: uuid,
          message: input,
          file_uuids: uploadedFiles,
        }),
      })

      const reader = response.body?.getReader()
      const decoder = new TextDecoder()
      let buffer = ''
      let assistantContent = ''

      while (reader) {
        const { done, value } = await reader.read()
        if (done) break
        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop() || ''

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            try {
              const event = JSON.parse(line.slice(6))
              handleSSEEvent(event, (content) => {
                assistantContent += content
                setStageText(assistantContent)
              })
            } catch (e) {
              // ignore parse errors
            }
          }
        }
      }

      if (assistantContent) {
        addMessage({ role: 'assistant', content: assistantContent })
      }
      setStageText('')
    } catch (err) {
      console.error('对话失败', err)
      addMessage({ role: 'assistant', content: '抱歉，处理请求时发生错误。' })
    } finally {
      setStreaming(false)
      clearUploadedFiles()
    }
    setInput('')
  }

  const handleSSEEvent = (event: any, onToken: (content: string) => void) => {
    switch (event.type) {
      case 'stage_change':
        setStageText(`[${getStageLabel(event.stage)}] 处理中...`)
        break
      case 'token':
        onToken(event.data?.content || event.content || '')
        break
      case 'interrupt':
        setInterrupt(event as InterruptEvent)
        break
      case 'complete':
        setStageText('')
        break
      case 'error':
        setStageText(`错误: ${event.message}`)
        break
    }
  }

  const handleResume = async (action: string, feedback: string = '') => {
    if (!currentSession || !interruptEvent) return
    setInterrupt(null)
    setStreaming(true)
    setStageText('继续处理中...')

    try {
      const response = await fetch('/api/v1/chat/resume', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${localStorage.getItem('token')}`,
        },
        body: JSON.stringify({
          session_uuid: currentSession.session_uuid,
          interrupt_type: interruptEvent.type,
          decision: { action, feedback },
        }),
      })

      const reader = response.body?.getReader()
      const decoder = new TextDecoder()
      let buffer = ''
      let assistantContent = ''

      while (reader) {
        const { done, value } = await reader.read()
        if (done) break
        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop() || ''
        for (const line of lines) {
          if (line.startsWith('data: ')) {
            try {
              const event = JSON.parse(line.slice(6))
              handleSSEEvent(event, (content) => {
                assistantContent += content
                setStageText(assistantContent)
              })
            } catch (e) {}
          }
        }
      }
      if (assistantContent) {
        addMessage({ role: 'assistant', content: assistantContent })
      }
      setStageText('')
    } catch (err) {
      console.error('恢复执行失败', err)
    } finally {
      setStreaming(false)
    }
  }

  const getStageLabel = (stage: string): string => {
    const labels: Record<string, string> = {
      intent_recognition: '意图识别',
      data_collection: '数据收集',
      data_analysis: '数据分析',
      data_confirmation: '数据确认',
      report_generation: '报表生成',
      report_preview: '报表预览',
      channel_forward: '渠道转发',
      completed: '已完成',
      failed: '失败',
    }
    return labels[stage] || stage
  }

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <h2 style={styles.title}>{currentSession?.title || '新报表任务'}</h2>
        <span style={styles.userInfo}>{user?.display_name}</span>
      </div>

      <div style={styles.messages}>
        {messages.map((msg, idx) => (
          <div key={idx} style={{ ...styles.message, ...(msg.role === 'user' ? styles.userMsg : styles.assistantMsg) }}>
            <div style={styles.messageRole}>{msg.role === 'user' ? '我' : 'Agent'}</div>
            <div style={styles.messageContent}>{msg.content}</div>
          </div>
        ))}
        {stageText && (
          <div style={{ ...styles.message, ...styles.assistantMsg }}>
            <div style={styles.messageRole}>Agent</div>
            <div style={styles.messageContent}>{stageText}</div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {interruptEvent?.type === 'data_confirmation' && (
        <DataConfirmPanel event={interruptEvent} onResume={handleResume} />
      )}
      {interruptEvent?.type === 'report_preview' && (
        <ReportPreview event={interruptEvent} onResume={handleResume} />
      )}

      <div style={styles.inputArea}>
        <FileUpload onUploaded={addUploadedFile} uploadedCount={uploadedFiles.length} />
        <div style={styles.inputRow}>
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && handleSend()}
            style={styles.input}
            placeholder="描述你需要的报表，例如：分析销售数据并生成Q3业绩报表"
            disabled={isStreaming}
          />
          <button onClick={handleSend} style={styles.sendBtn} disabled={isStreaming || !input.trim()}>
            {isStreaming ? '处理中' : '发送'}
          </button>
        </div>
      </div>
    </div>
  )
}

const styles: Record<string, React.CSSProperties> = {
  container: {
    display: 'flex',
    flexDirection: 'column',
    height: '100%',
    background: '#f5f7fa',
  },
  header: {
    padding: '16px 24px',
    background: 'white',
    borderBottom: '1px solid #e5e7eb',
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  title: {
    fontSize: '18px',
    fontWeight: 600,
    color: '#1a1a2e',
  },
  userInfo: {
    fontSize: '14px',
    color: '#6b7280',
  },
  messages: {
    flex: 1,
    overflowY: 'auto',
    padding: '24px',
    display: 'flex',
    flexDirection: 'column',
    gap: '16px',
  },
  message: {
    maxWidth: '75%',
    padding: '12px 16px',
    borderRadius: '12px',
  },
  userMsg: {
    alignSelf: 'flex-end',
    background: '#2563eb',
    color: 'white',
  },
  assistantMsg: {
    alignSelf: 'flex-start',
    background: 'white',
    border: '1px solid #e5e7eb',
    color: '#1a1a2e',
  },
  messageRole: {
    fontSize: '12px',
    fontWeight: 600,
    marginBottom: '4px',
    opacity: 0.7,
  },
  messageContent: {
    fontSize: '14px',
    lineHeight: 1.6,
    whiteSpace: 'pre-wrap',
  },
  inputArea: {
    padding: '16px 24px',
    background: 'white',
    borderTop: '1px solid #e5e7eb',
  },
  inputRow: {
    display: 'flex',
    gap: '12px',
    marginTop: '12px',
  },
  input: {
    flex: 1,
    padding: '12px 16px',
    border: '1px solid #d1d5db',
    borderRadius: '8px',
    fontSize: '14px',
    outline: 'none',
  },
  sendBtn: {
    padding: '12px 24px',
    background: '#2563eb',
    color: 'white',
    border: 'none',
    borderRadius: '8px',
    fontSize: '14px',
    fontWeight: 600,
    cursor: 'pointer',
  },
}

export default Chat
