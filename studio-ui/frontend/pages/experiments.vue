<template>
  <div>
    <!-- Header -->
    <div class="flex items-center justify-between mb-8">
      <div>
        <h1 class="text-3xl font-bold text-gray-900 dark:text-white">Experiments</h1>
        <p class="mt-1 text-gray-500 dark:text-gray-400">
          Track and compare your training runs
        </p>
      </div>
      <UButton
        to="/training"
        icon="i-heroicons-plus"
      >
        New Experiment
      </UButton>
    </div>

    <!-- Experiments Table -->
    <UCard v-if="experiments?.length">
      <UTable :columns="columns" :rows="experiments">
        <template #task-data="{ row }">
          <UBadge :color="getTaskColor(row.task)">
            {{ row.task }}
          </UBadge>
        </template>

        <template #status-data="{ row }">
          <UBadge :color="getStatusColor(row.status)">
            {{ row.status }}
          </UBadge>
        </template>

        <template #metrics-data="{ row }">
          <div v-if="row.metrics" class="text-sm">
            <template v-if="row.task === 'classification'">
              Acc: {{ formatMetric(JSON.parse(row.metrics).accuracy) }}
            </template>
            <template v-else-if="row.task === 'regression'">
              R²: {{ formatMetric(JSON.parse(row.metrics).r2_score) }}
            </template>
            <template v-else>
              -
            </template>
          </div>
          <span v-else class="text-gray-400">-</span>
        </template>

        <template #actions-data="{ row }">
          <div class="flex gap-1">
            <UButton
              v-if="row.status === 'completed'"
              variant="ghost"
              size="xs"
              icon="i-heroicons-chart-bar"
              @click="viewDetails(row)"
            />
            <UButton
              v-if="row.status === 'completed'"
              variant="ghost"
              size="xs"
              icon="i-heroicons-code-bracket"
              @click="exportCode(row)"
            />
            <UButton
              variant="ghost"
              size="xs"
              color="red"
              icon="i-heroicons-trash"
              @click="deleteExperiment(row)"
            />
          </div>
        </template>
      </UTable>
    </UCard>

    <!-- Empty State -->
    <UCard v-else>
      <div class="text-center py-12">
        <UIcon name="i-heroicons-beaker" class="w-16 h-16 mx-auto text-gray-300 dark:text-gray-600 mb-4" />
        <h3 class="text-lg font-medium text-gray-900 dark:text-white mb-2">No experiments yet</h3>
        <p class="text-gray-500 mb-4">Start training to create your first experiment</p>
        <UButton to="/training" icon="i-heroicons-plus">
          New Experiment
        </UButton>
      </div>
    </UCard>

    <!-- Comparison Chart -->
    <UCard v-if="completedExperiments.length > 1" class="mt-6">
      <template #header>
        <h3 class="text-lg font-semibold">Comparison</h3>
      </template>
      <div class="h-64">
        <canvas ref="chartCanvas" />
      </div>
    </UCard>

    <!-- Details Modal -->
    <UModal v-model="showDetailsModal" :ui="{ width: 'max-w-2xl' }">
      <UCard v-if="selectedExperiment">
        <template #header>
          <h3 class="text-lg font-semibold">{{ selectedExperiment.name }}</h3>
        </template>

        <div class="space-y-4">
          <!-- Metrics -->
          <div v-if="selectedExperiment.metrics">
            <h4 class="font-medium mb-2">Metrics</h4>
            <div class="grid grid-cols-2 gap-3">
              <div
                v-for="(value, key) in JSON.parse(selectedExperiment.metrics)"
                :key="key"
                class="p-3 bg-gray-50 dark:bg-gray-800 rounded"
              >
                <p class="text-sm text-gray-500">{{ formatMetricName(key) }}</p>
                <p class="text-lg font-semibold">{{ formatMetric(value) }}</p>
              </div>
            </div>
          </div>

          <!-- Feature Importance -->
          <div v-if="selectedExperiment.featureImportance">
            <h4 class="font-medium mb-2">Feature Importance</h4>
            <div class="space-y-2">
              <div
                v-for="item in JSON.parse(selectedExperiment.featureImportance).slice(0, 5)"
                :key="item.feature"
                class="flex items-center"
              >
                <span class="w-32 text-sm truncate">{{ item.feature }}</span>
                <div class="flex-1 bg-gray-200 dark:bg-gray-700 rounded-full h-2 ml-3">
                  <div
                    class="bg-primary-500 h-2 rounded-full"
                    :style="{ width: `${normalizeImportance(item.importance)}%` }"
                  />
                </div>
              </div>
            </div>
          </div>

          <!-- Details -->
          <div class="grid grid-cols-2 gap-3 text-sm">
            <div>
              <span class="text-gray-500">Target:</span>
              <span class="ml-2 font-medium">{{ selectedExperiment.targetColumn }}</span>
            </div>
            <div>
              <span class="text-gray-500">Trials:</span>
              <span class="ml-2 font-medium">{{ selectedExperiment.nTrials }}</span>
            </div>
            <div>
              <span class="text-gray-500">Duration:</span>
              <span class="ml-2 font-medium">{{ formatDuration(selectedExperiment.duration) }}</span>
            </div>
            <div>
              <span class="text-gray-500">Created:</span>
              <span class="ml-2 font-medium">{{ formatDate(selectedExperiment.createdAt) }}</span>
            </div>
          </div>
        </div>
      </UCard>
    </UModal>
  </div>
</template>

<script setup lang="ts">
import { Chart, registerables } from 'chart.js';

Chart.register(...registerables);

// Fetch experiments
const { data: experiments, refresh } = await useFetch('/api/experiments');

// State
const showDetailsModal = ref(false);
const selectedExperiment = ref<any>(null);
const chartCanvas = ref<HTMLCanvasElement>();

// Computed
const completedExperiments = computed(() => {
  return (experiments.value || []).filter((e: any) => e.status === 'completed');
});

// Table columns
const columns = [
  { key: 'name', label: 'Name' },
  { key: 'task', label: 'Task' },
  { key: 'targetColumn', label: 'Target' },
  { key: 'status', label: 'Status' },
  { key: 'metrics', label: 'Performance' },
  { key: 'actions', label: '' },
];

// Methods
function getTaskColor(task: string) {
  const colors: Record<string, string> = {
    classification: 'blue',
    regression: 'green',
    forecasting: 'purple',
  };
  return colors[task] || 'gray';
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

function formatMetric(value: number) {
  return value?.toFixed(4) || '-';
}

function formatMetricName(key: string) {
  return key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
}

function formatDuration(seconds: number) {
  if (!seconds) return '-';
  if (seconds < 60) return `${seconds}s`;
  return `${Math.floor(seconds / 60)}m ${seconds % 60}s`;
}

function formatDate(date: string) {
  return new Date(date).toLocaleDateString();
}

function viewDetails(experiment: any) {
  selectedExperiment.value = experiment;
  showDetailsModal.value = true;
}

function exportCode(experiment: any) {
  // Generate code based on experiment configuration
  const code = generateCode(experiment);
  const blob = new Blob([code], { type: 'text/x-python' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `${experiment.name.replace(/\s+/g, '_')}.py`;
  a.click();
  URL.revokeObjectURL(url);
}

function generateCode(exp: any) {
  return `"""
Generated by AutoXGBoost Studio
Experiment: ${exp.name}
Task: ${exp.task}
"""

import pandas as pd
from autoxgb import AutoXGBTrainer

# Load data
df = pd.read_csv("your_data.csv")

# Initialize trainer
trainer = AutoXGBTrainer(task='${exp.task}', n_trials=${exp.nTrials})

# Train model
X = df.drop(columns=['${exp.targetColumn}'])
y = df['${exp.targetColumn}']
trainer.fit(X, y)

# Make predictions
predictions = trainer.predict(X)

# Save model
trainer.save("model.pkl")
`;
}

async function deleteExperiment(experiment: any) {
  if (confirm(`Delete "${experiment.name}"?`)) {
    await $fetch(`/api/experiments/${experiment.id}`, { method: 'DELETE' });
    await refresh();
  }
}

function normalizeImportance(value: number) {
  if (!selectedExperiment.value?.featureImportance) return 0;
  const features = JSON.parse(selectedExperiment.value.featureImportance);
  const max = Math.max(...features.map((f: any) => f.importance));
  return (value / max) * 100;
}
</script>
