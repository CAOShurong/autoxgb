import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { Model } from '@/types'
import * as api from '@/services/api'

export const useModelsStore = defineStore('models', () => {
  const models = ref<Model[]>([])
  const currentModel = ref<Model | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function fetchModels() {
    loading.value = true
    error.value = null
    try {
      const response = await api.getModels()
      models.value = response.data
    } catch (e: any) {
      error.value = e.message || 'Failed to fetch models'
      throw e
    } finally {
      loading.value = false
    }
  }

  async function fetchModel(id: number) {
    loading.value = true
    error.value = null
    try {
      const response = await api.getModel(id)
      currentModel.value = response.data
      return response.data
    } catch (e: any) {
      error.value = e.message || 'Failed to fetch model'
      throw e
    } finally {
      loading.value = false
    }
  }

  async function toggleModelStatus(id: number, active: boolean) {
    try {
      await api.setModelActive(id, active)
      await fetchModels()
    } catch (e: any) {
      error.value = e.message || 'Failed to update model status'
      throw e
    }
  }

  async function deleteModel(id: number) {
    try {
      await api.deleteModel(id)
      models.value = models.value.filter((m) => m.id !== id)
    } catch (e: any) {
      error.value = e.message || 'Failed to delete model'
      throw e
    }
  }

  async function downloadModel(id: number) {
    try {
      const response = await api.downloadModel(id)
      return response
    } catch (e: any) {
      error.value = e.message || 'Failed to download model'
      throw e
    }
  }

  async function testPrediction(id: number, records: Record<string, unknown>[]) {
    try {
      const response = await api.predictWithModel(id, records)
      return response.data
    } catch (e: any) {
      error.value = e.message || 'Failed to test prediction'
      throw e
    }
  }

  return {
    models,
    currentModel,
    loading,
    error,
    fetchModels,
    fetchModel,
    toggleModelStatus,
    deleteModel,
    downloadModel,
    testPrediction,
  }
})
