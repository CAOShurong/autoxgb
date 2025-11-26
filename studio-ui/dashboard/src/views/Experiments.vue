<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex items-center justify-between">
      <div>
        <h2 class="text-2xl font-bold">Experiments</h2>
        <p class="text-gray-600 dark:text-gray-400 mt-1">
          Track and compare your training runs
        </p>
      </div>
      <div class="flex items-center space-x-2">
        <button
          v-if="experimentsStore.experiments.length"
          @click="exportAllExperiments"
          class="btn btn-secondary"
          title="Export all experiments"
        >
          <ArrowDownTrayIcon class="w-5 h-5 mr-2" />
          Export
        </button>
        <button
          v-if="experimentsStore.comparisonExperiments.length"
          @click="showComparisonModal = true"
          class="btn btn-secondary"
        >
          <ChartBarIcon class="w-5 h-5 mr-2" />
          Compare ({{ experimentsStore.comparisonExperiments.length }})
        </button>
        <button @click="$router.push('/training')" class="btn btn-primary">
          <PlusIcon class="w-5 h-5 mr-2" />
          New Experiment
        </button>
      </div>
    </div>

    <!-- Experiments Table -->
    <div v-if="!experimentsStore.loading && experimentsStore.experiments.length" class="card overflow-hidden">
      <div class="overflow-x-auto">
        <table class="w-full">
          <thead class="bg-gray-50 dark:bg-gray-800">
            <tr>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                <input
                  type="checkbox"
                  @change="toggleAll"
                  :checked="allSelected"
                  class="rounded"
                />
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Name
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Task
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Target
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Status
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Performance
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Actions
              </th>
            </tr>
          </thead>
          <tbody class="bg-white dark:bg-gray-900 divide-y divide-gray-200 dark:divide-gray-700">
            <tr
              v-for="exp in experimentsStore.experiments"
              :key="exp.id"
              class="hover:bg-gray-50 dark:hover:bg-gray-800 transition-colors"
            >
              <td class="px-6 py-4 whitespace-nowrap">
                <input
                  type="checkbox"
                  :checked="isSelected(exp)"
                  @change="toggleSelection(exp)"
                  class="rounded"
                />
              </td>
              <td class="px-6 py-4">
                <div class="text-sm font-medium text-gray-900 dark:text-white">
                  {{ exp.name }}
                </div>
                <div class="text-xs text-gray-500">
                  {{ formatDate(exp.createdAt) }}
                </div>
              </td>
              <td class="px-6 py-4 whitespace-nowrap">
                <span
                  :class="[
                    'badge',
                    {
                      'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200': exp.task === 'classification',
                      'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200': exp.task === 'regression',
                      'bg-purple-100 text-purple-800 dark:bg-purple-900 dark:text-purple-200': exp.task === 'forecasting',
                    },
                  ]"
                >
                  {{ exp.task }}
                </span>
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                {{ exp.targetColumn }}
              </td>
              <td class="px-6 py-4 whitespace-nowrap">
                <StatusBadge :status="exp.status" showDot />
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm">
                <div v-if="exp.metrics && exp.status === 'completed'">
                  <template v-if="exp.task === 'classification'">
                    Acc: {{ formatMetric(JSON.parse(exp.metrics as string).accuracy) }}
                  </template>
                  <template v-else-if="exp.task === 'regression'">
                    R²: {{ formatMetric(JSON.parse(exp.metrics as string).r2_score) }}
                  </template>
                  <template v-else>-</template>
                </div>
                <span v-else class="text-gray-400">-</span>
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm">
                <div class="flex items-center space-x-2">
                  <button
                    v-if="exp.status === 'completed'"
                    @click="viewDetails(exp)"
                    class="text-primary-600 hover:text-primary-900 dark:text-primary-400 dark:hover:text-primary-300"
                    title="View details"
                  >
                    <EyeIcon class="w-5 h-5" />
                  </button>
                  <button
                    v-if="exp.status === 'completed'"
                    @click="exportExperimentReport(exp)"
                    class="text-gray-600 hover:text-gray-900 dark:text-gray-400 dark:hover:text-gray-300"
                    title="Export report"
                  >
                    <DocumentArrowDownIcon class="w-5 h-5" />
                  </button>
                  <button
                    @click="deleteExperiment(exp)"
                    class="text-red-600 hover:text-red-900 dark:text-red-400 dark:hover:text-red-300"
                    title="Delete"
                  >
                    <TrashIcon class="w-5 h-5" />
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Empty State -->
    <div v-else-if="!experimentsStore.loading" class="card p-12 text-center">
      <BeakerIcon class="w-16 h-16 mx-auto text-gray-300 dark:text-gray-600 mb-4" />
      <h3 class="text-lg font-medium text-gray-900 dark:text-white mb-2">No experiments yet</h3>
      <p class="text-gray-500 mb-4">Start training to create your first experiment</p>
      <button @click="$router.push('/training')" class="btn btn-primary">
        <PlusIcon class="w-5 h-5 mr-2" />
        New Experiment
      </button>
    </div>

    <!-- Loading -->
    <div v-if="experimentsStore.loading" class="card p-12 text-center">
      <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
      <p class="text-gray-500 mt-4">Loading experiments...</p>
    </div>

    <!-- Detail Modal -->
    <Teleport to="body">
      <div
        v-if="showDetailModal && selectedExperiment"
        class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4"
        @click.self="showDetailModal = false"
      >
        <div class="card p-6 max-w-4xl w-full max-h-[90vh] overflow-y-auto">
          <div class="flex items-center justify-between mb-4">
            <h3 class="text-lg font-semibold">{{ selectedExperiment.name }}</h3>
            <button @click="showDetailModal = false" class="text-gray-400 hover:text-gray-600">
              <XMarkIcon class="w-6 h-6" />
            </button>
          </div>

          <!-- Metrics -->
          <div v-if="selectedExperiment.metrics" class="mb-6">
            <h4 class="font-medium mb-3">Metrics</h4>
            <div class="grid grid-cols-2 gap-3">
              <div
                v-for="(value, key) in JSON.parse(selectedExperiment.metrics as string)"
                :key="key"
                class="card p-3 bg-gray-50 dark:bg-gray-700"
              >
                <p class="text-sm text-gray-500 dark:text-gray-400">{{ formatMetricName(key) }}</p>
                <p class="text-lg font-semibold">{{ formatMetric(value) }}</p>
              </div>
            </div>
          </div>

          <!-- Feature Importance -->
          <div v-if="selectedExperiment.featureImportance" class="mb-6">
            <h4 class="font-medium mb-3">Feature Importance</h4>
            <div class="mb-4">
              <BarChart
                :data="getFeatureImportanceChartData(selectedExperiment)"
                :horizontal="true"
                :options="{
                  plugins: {
                    legend: { display: false },
                  },
                }"
              />
            </div>
          </div>

          <!-- Details -->
          <div class="grid grid-cols-2 gap-3 text-sm">
            <div>
              <span class="text-gray-500">Task:</span>
              <span class="ml-2 font-medium">{{ selectedExperiment.task }}</span>
            </div>
            <div>
              <span class="text-gray-500">Target:</span>
              <span class="ml-2 font-medium">{{ selectedExperiment.targetColumn }}</span>
            </div>
            <div>
              <span class="text-gray-500">Trials:</span>
              <span class="ml-2 font-medium">{{ selectedExperiment.nTrials }}</span>
            </div>
            <div v-if="selectedExperiment.duration">
              <span class="text-gray-500">Duration:</span>
              <span class="ml-2 font-medium">{{ formatDuration(selectedExperiment.duration) }}</span>
            </div>
          </div>
        </div>
      </div>
    </Teleport>

    <!-- Comparison Modal -->
    <Teleport to="body">
      <div
        v-if="showComparisonModal"
        class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4"
        @click.self="showComparisonModal = false"
      >
        <div class="card p-6 max-w-6xl w-full max-h-[90vh] overflow-y-auto">
          <div class="flex items-center justify-between mb-4">
            <h3 class="text-lg font-semibold">Compare Experiments</h3>
            <div class="flex items-center space-x-2">
              <button @click="experimentsStore.clearComparison()" class="btn btn-secondary btn-sm">
                Clear
              </button>
              <button @click="showComparisonModal = false" class="text-gray-400 hover:text-gray-600">
                <XMarkIcon class="w-6 h-6" />
              </button>
            </div>
          </div>

          <!-- Comparison Chart -->
          <div v-if="comparisonMetrics.length" class="mb-6">
            <h4 class="font-medium mb-3">Metrics Comparison</h4>
            <BarChart :data="getComparisonChartData()" />
          </div>

          <!-- Comparison Table -->
          <div class="overflow-x-auto">
            <table class="w-full text-sm">
              <thead>
                <tr class="border-b border-gray-200 dark:border-gray-700">
                  <th class="text-left py-2">Metric</th>
                  <th
                    v-for="exp in experimentsStore.comparisonExperiments"
                    :key="exp.id"
                    class="text-left py-2 px-4"
                  >
                    {{ exp.name }}
                  </th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="metric in comparisonMetrics" :key="metric" class="border-b border-gray-100 dark:border-gray-800">
                  <td class="py-2 font-medium">{{ formatMetricName(metric) }}</td>
                  <td
                    v-for="exp in experimentsStore.comparisonExperiments"
                    :key="exp.id"
                    class="py-2 px-4"
                  >
                    <span v-if="exp.metrics">
                      {{ formatMetric(JSON.parse(exp.metrics as string)[metric]) }}
                    </span>
                    <span v-else class="text-gray-400">-</span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { formatDistanceToNow } from 'date-fns'
import { useExperimentsStore } from '@/stores/experiments'
import { useUIStore } from '@/stores/ui'
import type { Experiment } from '@/types'
import StatusBadge from '@/components/StatusBadge.vue'
import BarChart from '@/components/BarChart.vue'
import { exportToJSON, exportToCSV, generateExperimentReport, downloadReport } from '@/utils/export'
import {
  BeakerIcon,
  PlusIcon,
  ChartBarIcon,
  EyeIcon,
  TrashIcon,
  XMarkIcon,
  ArrowDownTrayIcon,
  DocumentArrowDownIcon,
} from '@heroicons/vue/24/outline'

const experimentsStore = useExperimentsStore()
const uiStore = useUIStore()

const showDetailModal = ref(false)
const showComparisonModal = ref(false)
const selectedExperiment = ref<Experiment | null>(null)

const allSelected = computed(() => {
  return experimentsStore.experiments.length > 0 &&
    experimentsStore.experiments.every((exp) => isSelected(exp))
})

const comparisonMetrics = computed(() => {
  const metrics = new Set<string>()
  experimentsStore.comparisonExperiments.forEach((exp) => {
    if (exp.metrics) {
      Object.keys(JSON.parse(exp.metrics as string)).forEach((key) => metrics.add(key))
    }
  })
  return Array.from(metrics)
})

function isSelected(exp: Experiment) {
  return experimentsStore.comparisonExperiments.some((e) => e.id === exp.id)
}

function toggleSelection(exp: Experiment) {
  if (isSelected(exp)) {
    experimentsStore.removeFromComparison(exp.id)
  } else {
    experimentsStore.addToComparison(exp)
  }
}

function toggleAll() {
  if (allSelected.value) {
    experimentsStore.clearComparison()
  } else {
    experimentsStore.experiments.forEach((exp) => {
      if (!isSelected(exp)) {
        experimentsStore.addToComparison(exp)
      }
    })
  }
}

function viewDetails(exp: Experiment) {
  selectedExperiment.value = exp
  showDetailModal.value = true
}

async function deleteExperiment(exp: Experiment) {
  if (!confirm(`Delete "${exp.name}"? This cannot be undone.`)) return

  try {
    await experimentsStore.deleteExperiment(exp.id)
    uiStore.addNotification({
      type: 'success',
      title: 'Experiment deleted',
      message: `${exp.name} has been deleted`,
    })
  } catch (error) {
    uiStore.addNotification({
      type: 'error',
      title: 'Delete failed',
      message: 'Failed to delete experiment',
    })
  }
}

function formatDate(date: string) {
  return formatDistanceToNow(new Date(date), { addSuffix: true })
}

function formatMetric(value: number) {
  return value?.toFixed(4) || '-'
}

function formatMetricName(key: string) {
  return key.replace(/_/g, ' ').replace(/\b\w/g, (l) => l.toUpperCase())
}

function formatDuration(seconds: number) {
  if (seconds < 60) return `${seconds}s`
  return `${Math.floor(seconds / 60)}m ${seconds % 60}s`
}

function normalizeImportance(value: number) {
  if (!selectedExperiment.value?.featureImportance) return 0
  const features = JSON.parse(selectedExperiment.value.featureImportance as string)
  const max = Math.max(...features.map((f: any) => f.importance))
  return (value / max) * 100
}

function getFeatureImportanceChartData(experiment: Experiment) {
  if (!experiment.featureImportance) return { labels: [], datasets: [] }

  const features = JSON.parse(experiment.featureImportance as string)
  const top10 = features.slice(0, 10).reverse() // Reverse for horizontal bar chart

  return {
    labels: top10.map((f: any) => f.feature),
    datasets: [
      {
        label: 'Importance',
        data: top10.map((f: any) => f.importance),
        backgroundColor: 'rgba(59, 130, 246, 0.5)',
        borderColor: 'rgb(59, 130, 246)',
        borderWidth: 1,
      },
    ],
  }
}

function getComparisonChartData() {
  const colors = [
    'rgba(59, 130, 246, 0.5)', // blue
    'rgba(16, 185, 129, 0.5)', // green
    'rgba(251, 146, 60, 0.5)', // orange
    'rgba(139, 92, 246, 0.5)', // purple
    'rgba(236, 72, 153, 0.5)', // pink
  ]

  const borderColors = [
    'rgb(59, 130, 246)',
    'rgb(16, 185, 129)',
    'rgb(251, 146, 60)',
    'rgb(139, 92, 246)',
    'rgb(236, 72, 153)',
  ]

  return {
    labels: comparisonMetrics.value,
    datasets: experimentsStore.comparisonExperiments.map((exp, idx) => ({
      label: exp.name,
      data: comparisonMetrics.value.map((metric) => {
        if (!exp.metrics) return 0
        const metrics = JSON.parse(exp.metrics as string)
        return metrics[metric] || 0
      }),
      backgroundColor: colors[idx % colors.length],
      borderColor: borderColors[idx % borderColors.length],
      borderWidth: 1,
    })),
  }
}

function exportAllExperiments() {
  const exportData = {
    version: '1.0.0',
    exportDate: new Date().toISOString(),
    experiments: experimentsStore.experiments,
  }

  exportToJSON(exportData)

  uiStore.addNotification({
    type: 'success',
    title: 'Export complete',
    message: `Exported ${experimentsStore.experiments.length} experiments`,
  })
}

function exportExperimentReport(experiment: Experiment) {
  const report = generateExperimentReport(experiment)
  const filename = `${experiment.name.replace(/\s+/g, '-').toLowerCase()}-report.md`
  downloadReport(report, filename)

  uiStore.addNotification({
    type: 'success',
    title: 'Report downloaded',
    message: `${experiment.name} report saved as Markdown`,
  })
}

onMounted(() => {
  experimentsStore.fetchExperiments()
})
</script>
