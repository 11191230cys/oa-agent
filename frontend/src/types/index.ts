export interface User {
  id: number
  username: string
  display_name: string
  email?: string
}

export interface Session {
  session_uuid: string
  title: string
  status: string
  current_stage: string
  intent: string
  created_at: string
  completed_at?: string
}

export interface Message {
  id?: number
  role: 'user' | 'assistant' | 'system' | 'tool'
  content: string
  created_at?: string
}

export interface FileRecord {
  file_uuid: string
  filename: string
  file_type: string
  file_size: number
  row_count?: number
  created_at: string
}

export interface Template {
  template_uuid: string
  name: string
  description: string
  is_default: boolean
  theme_color: string
  font_family: string
  slide_count: number
  status: string
  created_at: string
}

export interface Report {
  report_uuid: string
  title: string
  slide_count: number
  file_size: number
  status: string
  analysis_summary: string
  created_at: string
}

export interface SSEEvent {
  type: string
  stage?: string
  node?: string
  data?: any
  message?: string
}

export interface InterruptEvent {
  type: 'data_confirmation' | 'report_preview'
  stage: string
  message: string
  analysis_result?: any
  data_preview?: {
    columns?: string[]
    rows?: any[][]
    total_rows?: number
  }
  report_file_path?: string
  report_preview_url?: string
  options: Array<{ action: string; label: string }>
}

export interface ForwardChannel {
  type: 'feishu' | 'dingtalk' | 'email'
  target: string
  message?: string
}
