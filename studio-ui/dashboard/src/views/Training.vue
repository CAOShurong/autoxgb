<template>
  <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
    <!-- Configuration Panel -->
    <div class="lg:col-span-2 space-y-6">
      <div class="card p-6">
        <h3 class="text-lg font-semibold mb-4">Configuration</h3>

        <div class="space-y-4">
          <!-- Dataset Selection -->
          <div>
            <label class="block text-sm font-medium mb-2">Dataset</label>
            <select v-model="config.datasetId" class="input" @change="onDatasetChange">
              <option :value="null">Select a dataset</option>
              <option v-for="dataset in datasetsStore.datasets" :key="dataset.id" :value="dataset.id">
                {{ dataset.name }} ({{ dataset.rows.toLocaleString() }} rows)
              </option>
            </select>
          </div>

          <!-- Target Column -->
          <div v-if="config.datasetId">
            <label class="block text-sm font-medium mb-2">Target Column</label>
            <select v-model="config.targetColumn" class="input">
              <option :value="null">Select target</option>
              <option v-for="col in selectedDatasetColumns" :key="col" :value="col">
                {{ col }}
              </option>
            </select>
          </div>

          <!-- Task Type -->
          <div v-if="config.targetColumn">
            <label class="block text-sm font-medium mb-2">Task Type</label>
            <div class="grid grid-cols-4 gap-2">
              <button
                v-for="task in taskOptions"
                :key="task"
                @click="config.task = task"
                :class="[
                  'btn',
                  config.task === task ? 'btn-primary' : 'btn-secondary',
                ]"
              >
                {{ task }}
              </button>
            </div>
          </div>

          <!-- Forecasting Options -->
          <template v-if="config.task === 'forecasting'">
            <div>
              <label class="block text-sm font-medium mb-2">Timestamp Column</label>
              <select v-model="config.timestampColumn" class="input">
                <option :value="null">Select timestamp</option>
                <option v-for="col in selectedDatasetColumns" :key="col" :value="col">
                  {{ col }}
                </option>
              </select>
            </div>

            <div class="grid grid-cols-2 gap-4">
              <div>
                <label class="block text-sm font-medium mb-2">Horizon</label>
                <input v-model.number="config.horizon" type="number" class="input" min="1" />
              </div>
              <div>
                <label class="block text-sm font-medium mb-2">Frequency</label>
                <select v-model="config.frequency" class="input">
                  <option value="D">Daily</option>
                  <option value="W">Weekly</option>
                  <option value="M">Monthly</option>
                  <option value="H">Hourly</option>
                </select>
              </div>
            </div>
          </template>

          <!-- Hyperparameter Trials -->
          <div>
            <label class="block text-sm font-medium mb-2">
              Hyperparameter Trials: {{ config.nTrials }}
            </label>
            <input
              v-model.number="config.nTrials"
              type="range"
              min="10"
              max="200"
              step="10"
              class="w-full"
            />
            <div class="flex justify-between text-xs text-gray-500 mt-1">
              <span>10 (faster)</span>
              <span>200 (better)</span>
            </div>
          </div>

          <!-- Test Size -->
          <div>
            <label class="block text-sm font-medium mb-2">
              Test Split: {{ Math.round(config.testSize * 100) }}%
            </label>
            <input
              v-model.number="config.testSize"
              type="range"
              min="0.1"
              max="0.4"
              step="0.05"
              class="w-full"
            />
          </div>

          <!-- Experiment Name -->
          <div>
            <label class="block text-sm font-medium mb-2">Experiment Name</label>
            <input v-model="config.name" type="text" class="input" placeholder="My Experiment" />
          </div>
        </div>

        <div class="mt-6">
          <button
            @click="startTraining"
            :disabled="!canTrain || training"
            class="btn btn-primary w-full disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <PlayCircleIcon v-if="!training" class="w-5 h-5 mr-2" />
            <span v-if="training">Training in progress...</span>
            <span v-else>Start Training</span>
          </button>
        </div>
      </div>

      <!-- Suggestions -->
      <div v-if="datasetsStore.suggestions.length" class="card p-6">
        <h3 class="text-lg font-semibold mb-4">Suggestions</h3>
        <div class="space-y-3">
          <div
            v-for="suggestion in datasetsStore.suggestions.slice(0, 3)"
            :key="suggestion.id"
            class="p-3 bg-gray-50 dark:bg-gray-700 rounded-lg"
          >
            <div class="flex items-center mb-1">
              <span
                :class="[
                  'badge badge-xs',
                  {
                    'badge-error': suggestion.priority === 'CRITICAL',
                    'badge-warning': suggestion.priority === 'HIGH',
                  },
                ]"
              >
                {{ suggestion.priority }}
              </span>
            </div>
            <p class="text-sm font-medium">{{ suggestion.title }}</p>
            <p class="text-xs text-gray-500 mt-1">{{ suggestion.description }}</p>
          </div>
        </div>
      </div>
    </div>

    <!-- Status Panel -->
    <div class="space-y-6">
      <!-- Current Status -->
      <div class="card p-6">
        <h3 class="text-lg font-semibold mb-4">Status</h3>

        <div v-if="experimentsStore.currentExperiment" class="space-y-4">
          <div class="flex items-center justify-between">
            <span class="text-sm text-gray-500">Status</span>
            <StatusBadge :status="experimentsStore.currentExperiment.status" showDot />
          </div>

          <!-- Progress Bar -->
          <div v-if="experimentsStore.currentExperiment.status === 'running'">
            <div class="mb-2">
              <div class="flex justify-between text-sm text-gray-500">
                <span>Progress</span>
                <span>{{ trainingProgress }}%</span>
              </div>
            </div>
            <div class="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2">
              <div
                class="bg-primary-600 h-2 rounded-full transition-all duration-500"
                :style="{ width: trainingProgress + '%' }"
              ></div>
            </div>
            <p class="text-xs text-gray-500 mt-2">
              Trial {{ currentTrial }} of {{ config.nTrials }}
            </p>
          </div>

          <!-- Results -->
          <div v-if="experimentsStore.currentExperiment.status === 'completed' && experimentsStore.currentExperiment.metrics">
            <h4 class="font-medium mb-2">Results</h4>
            <div class="space-y-2">
              <div
                v-for="(value, key) in experimentsStore.currentExperiment.metrics"
                :key="key"
                class="flex justify-between text-sm"
              >
                <span class="text-gray-500">{{ formatMetricName(key) }}</span>
                <span class="font-medium">{{ formatMetricValue(value) }}</span>
              </div>
            </div>

            <button
              @click="viewResults"
              class="btn btn-primary w-full mt-4"
            >
              View Full Results
            </button>
          </div>

          <!-- Error State -->
          <div v-if="experimentsStore.currentExperiment.status === 'failed'" class="p-3 bg-red-50 dark:bg-red-900/20 rounded-lg">
            <p class="text-sm text-red-700 dark:text-red-400">
              Training failed. Please check your configuration and try again.
            </p>
          </div>
        </div>

        <div v-else class="text-center py-8 text-gray-500">
          <ClockIcon class="w-12 h-12 mx-auto mb-3 opacity-50" />
          <p>No training in progress</p>
          <p class="text-sm mt-1">Configure and start training</p>
        </div>
      </div>

      <!-- Logs -->
      <div v-if="trainingStore.logs.length" class="card p-6">
        <h3 class="text-lg font-semibold mb-4">Logs</h3>
        <div class="bg-gray-900 rounded-lg p-4 max-h-64 overflow-y-auto font-mono text-xs text-gray-300">
          <div v-for="(log, index) in trainingStore.logs" :key="index" class="mb-1">
            {{ log }}
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, reactive, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useDatasetsStore } from '@/stores/datasets'
import { useExperimentsStore } from '@/stores/experiments'
import { useTrainingStore } from '@/stores/training'
import { useUIStore } from '@/stores/ui'
import { websocketService } from '@/services/websocket'
import StatusBadge from '@/components/StatusBadge.vue'
import { PlayCircleIcon, ClockIcon } from '@heroicons/vue/24/outline'

const route = useRoute()
const router = useRouter()
const datasetsStore = useDatasetsStore()
const experimentsStore = useExperimentsStore()
const trainingStore = useTrainingStore()
const uiStore = useUIStore()

const training = ref(false)
const trainingProgress = ref(0)
const currentTrial = ref(0)
const pollInterval = ref<number | null>(null)
const useWebSocket = ref(true) // Toggle between WebSocket and polling
const wsUnsubscribe = ref<(() => void) | null>(null)

const config = reactive({
  datasetId: route.query.dataset ? Number(route.query.dataset) : null,
  targetColumn: null as string | null,
  task: 'Auto-detect',
  timestampColumn: null as string | null,
  horizon: 30,
  frequency: 'D',
  nTrials: 50,
  testSize: 0.2,
  name: '',
})

const taskOptions = ['Auto-detect', 'classification', 'regression', 'forecasting']

const selectedDataset = computed(() => {
  return datasetsStore.datasets.find((d) => d.id === config.datasetId)
})

const selectedDatasetColumns = computed(() => {
  if (!selectedDataset.value) return []
  return selectedDataset.value.columnNames
})

const canTrain = computed(() => {
  return config.datasetId && config.targetColumn && config.name &&
    (config.task !== 'forecasting' || config.timestampColumn)
})

async function onDatasetChange() {
  if (config.datasetId) {
    await datasetsStore.fetchSuggestions(config.datasetId)
  }
}

async function startTraining() {
  if (!canTrain.value) return

  training.value = true
  trainingProgress.value = 0
  currentTrial.value = 0

  try {
    trainingStore.addLog('Starting training...')

    const experiment = await experimentsStore.createExperiment({
      name: config.name,
      datasetId: config.datasetId!,
      task: config.task === 'Auto-detect' ? 'classification' : config.task as any,
      targetColumn: config.targetColumn!,
      timestampColumn: config.timestampColumn || undefined,
      nTrials: config.nTrials,
      testSize: config.testSize,
      horizon: config.horizon,
      frequency: config.frequency,
    })

    trainingStore.addLog(`Experiment created: ${experiment.name}`)

    // Use WebSocket for real-time updates if available, otherwise fall back to polling
    if (useWebSocket.value && websocketService.connected.value) {
      setupWebSocketListeners(experiment.id)
    } else {
      setupPolling(experiment.id)
    }

  } catch (error: any) {
    uiStore.addNotification({
      type: 'error',
      title: 'Failed to start training',
      message: error.message || 'Unknown error',
    })
    trainingStore.addLog(`Error: ${error.message}`)
    training.value = false
  }
}

function setupWebSocketListeners(experimentId: number) {
  trainingStore.addLog('Connected via WebSocket for real-time updates')

  // Subscribe to training progress events
  const progressUnsub = websocketService.on('training_progress', (data) => {
    if (data.experimentId === experimentId) {
      trainingProgress.value = data.progress || 0
      currentTrial.value = data.currentTrial || 0

      if (data.log) {
        trainingStore.addLog(data.log)
      }

      if (data.metrics) {
        // Update current experiment metrics in real-time
        if (experimentsStore.currentExperiment) {
          experimentsStore.currentExperiment.metrics = data.metrics
        }
      }
    }
  })

  // Subscribe to completion events
  const completeUnsub = websocketService.on('training_complete', (data) => {
    if (data.experimentId === experimentId) {
      trainingProgress.value = 100
      currentTrial.value = config.nTrials
      trainingStore.addLog('Training completed successfully!')

      // Fetch final experiment data
      experimentsStore.fetchExperiment(experimentId)

      cleanup()

      uiStore.addNotification({
        type: 'success',
        title: 'Training complete',
        message: `${config.name} finished training`,
      })
    }
  })

  // Subscribe to failure events
  const failedUnsub = websocketService.on('training_failed', (data) => {
    if (data.experimentId === experimentId) {
      trainingStore.addLog(`Training failed: ${data.error || 'Unknown error'}`)

      cleanup()

      uiStore.addNotification({
        type: 'error',
        title: 'Training failed',
        message: data.error || 'Check logs for details',
      })
    }
  })

  // Store unsubscribe functions
  wsUnsubscribe.value = () => {
    progressUnsub()
    completeUnsub()
    failedUnsub()
  }
}

function setupPolling(experimentId: number) {
  trainingStore.addLog('Using polling for status updates (WebSocket unavailable)')

  // Poll for status updates
  pollInterval.value = window.setInterval(async () => {
    await experimentsStore.fetchExperiment(experimentId)

    if (experimentsStore.currentExperiment) {
      const status = experimentsStore.currentExperiment.status

      if (status === 'running') {
        // Simulate progress
        trainingProgress.value = Math.min(trainingProgress.value + 2, 95)
        currentTrial.value = Math.floor((trainingProgress.value / 100) * config.nTrials)
      } else if (status === 'completed') {
        trainingProgress.value = 100
        currentTrial.value = config.nTrials
        trainingStore.addLog('Training completed successfully!')
        cleanup()

        uiStore.addNotification({
          type: 'success',
          title: 'Training complete',
          message: `${config.name} finished training`,
        })
      } else if (status === 'failed') {
        trainingStore.addLog('Training failed')
        cleanup()

        uiStore.addNotification({
          type: 'error',
          title: 'Training failed',
          message: 'Check logs for details',
        })
      }
    }
  }, 2000)
}

function cleanup() {
  training.value = false
  stopPolling()

  if (wsUnsubscribe.value) {
    wsUnsubscribe.value()
    wsUnsubscribe.value = null
  }
}

function stopPolling() {
  if (pollInterval.value) {
    clearInterval(pollInterval.value)
    pollInterval.value = null
  }
  training.value = false
}

function viewResults() {
  if (experimentsStore.currentExperiment) {
    router.push(`/experiments`)
  }
}

function formatMetricName(key: string) {
  return key.replace(/_/g, ' ').replace(/\b\w/g, (l) => l.toUpperCase())
}

function formatMetricValue(value: number) {
  return typeof value === 'number' ? value.toFixed(4) : value
}

onMounted(async () => {
  await datasetsStore.fetchDatasets()

  if (config.datasetId) {
    await datasetsStore.fetchSuggestions(config.datasetId)
  }

  // Connect to WebSocket if not already connected
  if (!websocketService.connected.value) {
    websocketService.connect()
  }
})

// Cleanup on unmount
onUnmounted(() => {
  cleanup()
})

watch(() => route.path, () => {
  cleanup()
})
</script>
