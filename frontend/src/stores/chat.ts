import { create } from 'zustand'
import type { Message, InterruptEvent, Session } from '../types'

interface ChatState {
  currentSession: Session | null
  messages: Message[]
  isStreaming: boolean
  interruptEvent: InterruptEvent | null
  uploadedFiles: string[]
  setCurrentSession: (session: Session | null) => void
  addMessage: (message: Message) => void
  setMessages: (messages: Message[]) => void
  setStreaming: (streaming: boolean) => void
  setInterrupt: (event: InterruptEvent | null) => void
  addUploadedFile: (fileUuid: string) => void
  clearUploadedFiles: () => void
  reset: () => void
}

export const useChatStore = create<ChatState>((set) => ({
  currentSession: null,
  messages: [],
  isStreaming: false,
  interruptEvent: null,
  uploadedFiles: [],

  setCurrentSession: (session) => set({ currentSession: session }),
  addMessage: (message) => set((state) => ({ messages: [...state.messages, message] })),
  setMessages: (messages) => set({ messages }),
  setStreaming: (streaming) => set({ isStreaming: streaming }),
  setInterrupt: (event) => set({ interruptEvent: event }),
  addUploadedFile: (fileUuid) =>
    set((state) => ({ uploadedFiles: [...state.uploadedFiles, fileUuid] })),
  clearUploadedFiles: () => set({ uploadedFiles: [] }),
  reset: () =>
    set({
      currentSession: null,
      messages: [],
      isStreaming: false,
      interruptEvent: null,
      uploadedFiles: [],
    }),
}))
