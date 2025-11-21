<template>
  <div>
    <!-- Header -->
    <div class="mb-8">
      <h1 class="text-3xl font-bold text-gray-900 dark:text-white">Training</h1>
      <p class="mt-1 text-gray-500 dark:text-gray-400">
        Configure and train your ML models
      </p>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <!-- Configuration -->
      <div class="lg:col-span-2 space-y-6">
        <UCard>
          <template #header>
            <h3 class="text-lg font-semibold">Configuration</h3>
          </template>

          <div class="space-y-4">
            <!-- Dataset Selection -->
            <UFormGroup label="Dataset">
              <USelectMenu
                v-model="config.datasetId"
                :options="datasetOptions"
                placeholder="Select a dataset"
                option-attribute="label"
                value-attribute="value"
              />
            </UFormGroup>

            <!-- Target Column -->
            <UFormGroup label="Target Column">
              <USelectMenu
                v-model="config.targetColumn"
                :options="columnOptions"
                placeholder="Select target"
                :disabled="!config.datasetId"
              />
            </UFormGroup>

            <!-- Task Type -->
            <UFormGroup label="Task Type">
              <USelectMenu
                v-model="config.task"
                :options="taskOptions"
              />
            </UFormGroup>

            <!-- Forecasting Options -->
            <template v-if="config.task === 'forecasting'">
              <UFormGroup label="Timestamp Column">
                <USelectMenu
                  v-model="config.timestampColumn"
                  :options="columnOptions"
                  placeholder="Select timestamp"
                />
              </UFormGroup>

              <div class="grid grid-cols-2 gap-4">
                <UFormGroup label="Horizon">
                  <UInput v-model.number="config.horizon" type="number" />
                </UFormGroup>
                <UFormGroup label="Frequency">
                  <USelectMenu
                    v-model="config.frequency"
                    :options="frequencyOptions"
                  />
                </UFormGroup>
              </div>
            </template>

            <!-- Hyperparameter Trials -->
            <UFormGroup label="Hyperparameter Trials">
              <URange v-model="config.nTrials" :min="10" :max="200" :step="10" />
              <p class="text-sm text-gray-500 mt-1">{{ config.nTrials }} trials</p>
            </UFormGroup>

            <!-- Test Size -->
            <UFormGroup label="Test Size">
              <URange v-model="config.testSize" :min="0.1" :max="0.4" :step="0.05" />
              <p class="text-sm text-gray-500 mt-1">{{ Math.round(config.testSize * 100) }}%</p>
            </UFormGroup>

            <!-- Experiment Name -->
            <UFormGroup label="Experiment Name">
              <UInput v-model="config.name" placeholder="My Experiment" />
            </UFormGroup>
          </div>

          <template #footer>
            <UButton
              icon="i-heroicons-play"
              :loading="training"
              :disabled="!canTrain"
              @click="startTraining"
            >
              Start Training
            </UButton>
          </template>
        </UCard>
      </div>

      <!-- Training Status -->
      <div class="space-y-6">
        <!-- Current Status -->
        <UCard>
          <template #header>
            <h3 class="text-lg font-semibold">Status</h3>
          </template>

          <div v-if="currentExperiment" class="space-y-4">
            <div class="flex items-center justify-between">
              <span class="text-gray-500">Status</span>
              <UBadge :color="getStatusColor(currentExperiment.status)">
                {{ currentExperiment.status }}
              </UBadge>
            </div>

            <div v-if="currentExperiment.status === 'running'">
              <UProgress :value="trainingProgress" />
              <p class="text-sm text-gray-500 mt-1">{{ trainingProgress }}% complete</p>
            </div>

            <div v-if="currentExperiment.status === 'completed' && currentExperiment.metrics">
              <h4 class="font-medium mb-2">Results</h4>
              <div class="space-y-2">
                <div
                  v-for="(value, key) in JSON.parse(currentExperiment.metrics)"
                  :key="key"
                  class="flex justify-between text-sm"
                >
                  <span class="text-gray-500">{{ formatMetricName(key) }}</span>
                  <span class="font-medium">{{ formatMetricValue(value) }}</span>
                </div>
              </div>
            </div>
          </div>

          <div v-else class="text-center py-8 text-gray-500">
            <UIcon name="i-heroicons-clock" class="w-12 h-12 mx-auto mb-3" />
            <p>No training in progress</p>
          </div>
        </UCard>

        <!-- Suggestions -->
        <UCard v-if="suggestions.length">
          <template #header>
            <h3 class="text-lg font-semibold">Suggestions</h3>
          </template>
          <div class="space-y-3">
            <div
              v-for="suggestion in suggestions.slice(0, 3)"
              :key="suggestion.id"
              class="p-2 bg-gray-50 dark:bg-gray-800 rounded text-sm"
            >
              <div class="flex items-center mb-1">
                <UBadge :color="getPriorityColor(suggestion.priority)" size="xs">
                  {{ suggestion.priority }}
                </UBadge>
              </div>
              <p class="text-gray-700 dark:text-gray-300">{{ suggestion.title }}</p>
            </div>
          </div>
        </UCard>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
const route = useRoute();

// Fetch data
const { data: datasets } = await useFetch('/api/datasets');
const suggestions = ref<any[]>([]);

// Configuration state
const config = reactive({
  datasetId: route.query.dataset ? Number(route.query.dataset) : null,
  targetColumn: '',
  task: 'Auto-detect',
  timestampColumn: '',
  horizon: 30,
  frequency: 'D',
  nTrials: 50,
  testSize: 0.2,
  name: '',
});

// Training state
const training = ref(false);
const currentExperiment = ref<any>(null);
const trainingProgress = ref(0);

// Computed
const datasetOptions = computed(() => {
  return (datasets.value || []).map((d: any) => ({
    label: d.name,
    value: d.id,
  }));
});

const selectedDataset = computed(() => {
  return (datasets.value || []).find((d: any) => d.id === config.datasetId);
});

const columnOptions = computed(() => {
  if (!selectedDataset.value) return [];
  return JSON.parse(selectedDataset.value.columnNames);
});

const canTrain = computed(() => {
  return config.datasetId && config.targetColumn && config.name;
});

const taskOptions = ['Auto-detect', 'classification', 'regression', 'forecasting'];
const frequencyOptions = [
  { label: 'Daily', value: 'D' },
  { label: 'Weekly', value: 'W' },
  { label: 'Monthly', value: 'M' },
  { label: 'Hourly', value: 'H' },
];

// Watch for dataset changes
watch(() => config.datasetId, async (id) => {
  if (id) {
    const { data } = await useFetch(`/api/datasets/${id}/suggestions`);
    suggestions.value = data.value || [];
  }
});

// Methods
async function startTraining() {
  training.value = true;
  trainingProgress.value = 0;

  try {
    const experiment = await $fetch('/api/experiments', {
      method: 'POST',
      body: {
        ...config,
        task: config.task === 'Auto-detect' ? null : config.task,
      },
    });

    currentExperiment.value = experiment;

    // Poll for status updates
    const interval = setInterval(async () => {
      const { data } = await useFetch(`/api/experiments/${experiment.id}`);
      currentExperiment.value = data.value;

      if (data.value?.status === 'completed' || data.value?.status === 'failed') {
        clearInterval(interval);
        training.value = false;
      } else {
        trainingProgress.value = Math.min(trainingProgress.value + 5, 95);
      }
    }, 2000);

  } catch (error) {
    console.error('Training failed:', error);
    training.value = false;
  }
}

function getStatusColor(status: string) {
  const colors: Record<string, string> = {
    completed: 'green',
    running: 'blue',
    pending: 'yellow',
    failed: 'red',
  };
  return colors[status] || 'gray';
}

function getPriorityColor(priority: string) {
  const colors: Record<string, string> = {
    CRITICAL: 'red',
    HIGH: 'orange',
    MEDIUM: 'yellow',
    LOW: 'blue',
  };
  return colors[priority] || 'gray';
}

function formatMetricName(key: string) {
  return key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
}

function formatMetricValue(value: number) {
  return typeof value === 'number' ? value.toFixed(4) : value;
}
</script>
