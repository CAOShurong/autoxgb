import axios from 'axios'
import type {
  Dataset,
  Experiment,
  Model,
  Suggestion,
  ChatMessage,
  DashboardStats,
  TrainingProgress,
} from '@/types'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Dashboard
export const getDashboardStats = () =>
  api.get<DashboardStats>('/dashboard')

// Datasets
export const getDatasets = () =>
  api.get<Dataset[]>('/datasets')

export const getDataset = (id: number) =>
  api.get<Dataset>(`/datasets/${id}`)

export const uploadDataset = (formData: FormData) =>
  api.post<Dataset>('/datasets', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })

export const deleteDataset = (id: number) =>
  api.delete(`/datasets/${id}`)

export const analyzeDataset = (id: number) =>
  api.post<{ suggestions: Suggestion[] }>(`/datasets/${id}/analyze`)

export const getDatasetSuggestions = (id: number) =>
  api.get<Suggestion[]>(`/datasets/${id}/suggestions`)

// Experiments
export const getExperiments = () =>
  api.get<Experiment[]>('/experiments')

export const getExperiment = (id: number) =>
  api.get<Experiment>(`/experiments/${id}`)

export const createExperiment = (data: Partial<Experiment>) =>
  api.post<Experiment>('/experiments', data)

export const deleteExperiment = (id: number) =>
  api.delete(`/experiments/${id}`)

// Models
export const getModels = () =>
  api.get<Model[]>('/models')

export const getModel = (id: number) =>
  api.get<Model>(`/models/${id}`)

export const deleteModel = (id: number) =>
  api.delete(`/models/${id}`)

export const setModelActive = (id: number, isActive: boolean) =>
  api.patch(`/models/${id}/active`, { isActive })

// Chat
export const sendChatMessage = (message: string, context: Record<string, any>) =>
  api.post<{ message: string; intent: string; actions: any[] }>('/chat', {
    message,
    context,
  })

export const getChatHistory = (sessionId: string) =>
  api.get<ChatMessage[]>(`/chat/${sessionId}`)

// Training (will use WebSocket in components)
export const getTrainingStatus = (experimentId: number) =>
  api.get<TrainingProgress>(`/train/${experimentId}/status`)

export default api
