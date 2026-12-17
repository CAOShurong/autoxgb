import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { Experiment } from '@/types'
import * as api from '@/services/api'
import { isTrainingActive } from './training'

export const useExperimentsStore = defineStore('experiments', () => {
  const experiments = ref<Experiment[]>([])
  const currentExperiment = ref<Experiment | null>(null)
  const comparisonExperiments = ref<Experiment[]>([])
  const loading = ref(false)
  const error = ref<string | null>(null)

  const completedExperiments = computed(() =>
    experiments.value.filter((e) => e.status === 'completed')
  )

  const runningExperiments = computed(() =>
    experiments.value.filter((e) => isTrainingActive(e.status))
  )

  async function fetchExperiments() {
    loading.value = true
    error.value = null
    try {
      const response = await api.getExperiments()
      experiments.value = response.data
    } catch (e: any) {
      error.value = e.message || 'Failed to fetch experiments'
    } finally {
      loading.value = false
    }
  }

  async function fetchExperiment(id: number) {
    loading.value = true
    error.value = null
    try {
      const response = await api.getExperiment(id)
      currentExperiment.value = response.data
    } catch (e: any) {
      error.value = e.message || 'Failed to fetch experiment'
    } finally {
      loading.value = false
    }
  }

  async function createExperiment(data: Partial<Experiment>) {
    loading.value = true
    error.value = null
    try {
      const response = await api.createExperiment(data)
      experiments.value.unshift(response.data)
      currentExperiment.value = response.data
      return response.data
    } catch (e: any) {
      error.value = e.message || 'Failed to create experiment'
      throw e
    } finally {
      loading.value = false
    }
  }

  async function deleteExperiment(id: number) {
    loading.value = true
    error.value = null
    try {
      await api.deleteExperiment(id)
      experiments.value = experiments.value.filter((e) => e.id !== id)
    } catch (e: any) {
      error.value = e.message || 'Failed to delete experiment'
    } finally {
      loading.value = false
    }
  }

  function addToComparison(experiment: Experiment) {
    if (!comparisonExperiments.value.find((e) => e.id === experiment.id)) {
      comparisonExperiments.value.push(experiment)
    }
  }

  function removeFromComparison(experimentId: number) {
    comparisonExperiments.value = comparisonExperiments.value.filter(
      (e) => e.id !== experimentId
    )
  }

  function clearComparison() {
    comparisonExperiments.value = []
  }

  return {
    experiments,
    currentExperiment,
    comparisonExperiments,
    completedExperiments,
    runningExperiments,
    loading,
    error,
    fetchExperiments,
    fetchExperiment,
    createExperiment,
    deleteExperiment,
    addToComparison,
    removeFromComparison,
    clearComparison,
  }
})
