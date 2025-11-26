import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { ChatMessage, ChatSession } from '@/types'
import * as api from '@/services/api'

export const useChatStore = defineStore('chat', () => {
  const sessions = ref<ChatSession[]>([])
  const currentSession = ref<ChatSession | null>(null)
  const messages = ref<ChatMessage[]>([])
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function fetchSessions() {
    loading.value = true
    error.value = null
    try {
      const response = await api.getChatSessions()
      sessions.value = response.data
    } catch (e: any) {
      error.value = e.message || 'Failed to fetch sessions'
      throw e
    } finally {
      loading.value = false
    }
  }

  async function createSession(datasetId?: number) {
    try {
      const response = await api.createChatSession(datasetId)
      currentSession.value = response.data
      sessions.value.unshift(response.data)
      messages.value = []
      return response.data
    } catch (e: any) {
      error.value = e.message || 'Failed to create session'
      throw e
    }
  }

  async function fetchMessages(sessionId: number) {
    loading.value = true
    error.value = null
    try {
      const response = await api.getChatMessages(sessionId)
      messages.value = response.data
    } catch (e: any) {
      error.value = e.message || 'Failed to fetch messages'
      throw e
    } finally {
      loading.value = false
    }
  }

  async function sendMessage(sessionId: number, content: string) {
    try {
      const response = await api.sendChatMessage(sessionId, content)

      // Add user message
      messages.value.push({
        id: response.data.userMessage.id,
        sessionId,
        role: 'user',
        content,
        timestamp: new Date().toISOString(),
      })

      // Add assistant response
      messages.value.push({
        id: response.data.assistantMessage.id,
        sessionId,
        role: 'assistant',
        content: response.data.assistantMessage.content,
        timestamp: response.data.assistantMessage.timestamp,
        actions: response.data.assistantMessage.actions,
      })

      return response.data
    } catch (e: any) {
      error.value = e.message || 'Failed to send message'
      throw e
    }
  }

  async function deleteSession(sessionId: number) {
    try {
      await api.deleteChatSession(sessionId)
      sessions.value = sessions.value.filter((s) => s.id !== sessionId)
      if (currentSession.value?.id === sessionId) {
        currentSession.value = null
        messages.value = []
      }
    } catch (e: any) {
      error.value = e.message || 'Failed to delete session'
      throw e
    }
  }

  function setCurrentSession(session: ChatSession | null) {
    currentSession.value = session
    if (session) {
      fetchMessages(session.id)
    } else {
      messages.value = []
    }
  }

  return {
    sessions,
    currentSession,
    messages,
    loading,
    error,
    fetchSessions,
    createSession,
    fetchMessages,
    sendMessage,
    deleteSession,
    setCurrentSession,
  }
})
