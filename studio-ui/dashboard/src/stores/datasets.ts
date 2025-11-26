import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { Dataset, Suggestion } from '@/types'
import * as api from '@/services/api'

export const useDatasetsStore = defineStore('datasets', () => {
  const datasets = ref<Dataset[]>([])
  const currentDataset = ref<Dataset | null>(null)
  const suggestions = ref<Suggestion[]>([])
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function fetchDatasets() {
    loading.value = true
    error.value = null
    try {
      const response = await api.getDatasets()
      datasets.value = response.data
    } catch (e: any) {
      error.value = e.message || 'Failed to fetch datasets'
    } finally {
      loading.value = false
    }
  }

  async function fetchDataset(id: number) {
    loading.value = true
    error.value = null
    try {
      const response = await api.getDataset(id)
      currentDataset.value = response.data
    } catch (e: any) {
      error.value = e.message || 'Failed to fetch dataset'
    } finally {
      loading.value = false
    }
  }

  async function uploadDataset(formData: FormData) {
    loading.value = true
    error.value = null
    try {
      const response = await api.uploadDataset(formData)
      datasets.value.unshift(response.data)
      return response.data
    } catch (e: any) {
      error.value = e.message || 'Failed to upload dataset'
      throw e
    } finally {
      loading.value = false
    }
  }

  async function deleteDataset(id: number) {
    loading.value = true
    error.value = null
    try {
      await api.deleteDataset(id)
      datasets.value = datasets.value.filter((d) => d.id !== id)
    } catch (e: any) {
      error.value = e.message || 'Failed to delete dataset'
    } finally {
      loading.value = false
    }
  }

  async function analyzeDataset(id: number) {
    loading.value = true
    error.value = null
    try {
      const response = await api.analyzeDataset(id)
      suggestions.value = response.data.suggestions
    } catch (e: any) {
      error.value = e.message || 'Failed to analyze dataset'
    } finally {
      loading.value = false
    }
  }

  async function fetchSuggestions(id: number) {
    loading.value = true
    error.value = null
    try {
      const response = await api.getDatasetSuggestions(id)
      suggestions.value = response.data
    } catch (e: any) {
      error.value = e.message || 'Failed to fetch suggestions'
    } finally {
      loading.value = false
    }
  }

  return {
    datasets,
    currentDataset,
    suggestions,
    loading,
    error,
    fetchDatasets,
    fetchDataset,
    uploadDataset,
    deleteDataset,
    analyzeDataset,
    fetchSuggestions,
  }
})
