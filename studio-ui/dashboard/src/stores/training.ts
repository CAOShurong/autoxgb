import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { ExperimentStatus, TrainingProgress } from '@/types'
import { cancelTraining, getTrainingStatus } from '@/services/api'

export function isTrainingActive(status: ExperimentStatus) {
  return status === 'queued' || status === 'running' || status === 'cancelling'
}

export const useTrainingStore = defineStore('training', () => {
  const currentTraining = ref<TrainingProgress | null>(null)
  const logs = ref<string[]>([])
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function fetchTrainingStatus(experimentId: number) {
    try {
      const response = await getTrainingStatus(experimentId)
      currentTraining.value = response.data

      if (response.data.logs) {
        logs.value = response.data.logs
      }
    } catch (e: any) {
      error.value = e.message || 'Failed to fetch training status'
    }
  }

  async function requestCancellation(experimentId: number) {
    loading.value = true
    try {
      const response = await cancelTraining(experimentId)
      return response.data.status
    } finally {
      loading.value = false
    }
  }

  function clearTraining() {
    currentTraining.value = null
    logs.value = []
    error.value = null
  }

  function addLog(message: string) {
    logs.value.push(`[${new Date().toLocaleTimeString()}] ${message}`)
  }

  return {
    currentTraining,
    logs,
    loading,
    error,
    fetchTrainingStatus,
    requestCancellation,
    clearTraining,
    addLog,
  }
})
