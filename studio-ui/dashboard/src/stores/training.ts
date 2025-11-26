import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { TrainingProgress } from '@/types'
import { getTrainingStatus } from '@/services/api'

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
    clearTraining,
    addLog,
  }
})
