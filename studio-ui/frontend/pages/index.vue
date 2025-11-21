<template>
  <div>
    <!-- Header -->
    <div class="mb-8">
      <h1 class="text-3xl font-bold text-gray-900 dark:text-white">Dashboard</h1>
      <p class="mt-1 text-gray-500 dark:text-gray-400">
        Welcome to AutoXGBoost Studio - Enterprise-grade ML platform
      </p>
    </div>

    <!-- Stats Cards -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
      <UCard v-for="stat in stats" :key="stat.name">
        <div class="flex items-center">
          <div class="p-3 rounded-lg" :class="stat.bgColor">
            <UIcon :name="stat.icon" class="w-6 h-6" :class="stat.iconColor" />
          </div>
          <div class="ml-4">
            <p class="text-sm font-medium text-gray-500 dark:text-gray-400">{{ stat.name }}</p>
            <p class="text-2xl font-semibold text-gray-900 dark:text-white">{{ stat.value }}</p>
          </div>
        </div>
      </UCard>
    </div>

    <!-- Quick Actions -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
      <UCard>
        <template #header>
          <h3 class="text-lg font-semibold">Quick Actions</h3>
        </template>
        <div class="grid grid-cols-2 gap-4">
          <UButton
            to="/datasets"
            icon="i-heroicons-arrow-up-tray"
            variant="soft"
            block
          >
            Upload Dataset
          </UButton>
          <UButton
            to="/training"
            icon="i-heroicons-play"
            variant="soft"
            color="green"
            block
          >
            Start Training
          </UButton>
          <UButton
            to="/experiments"
            icon="i-heroicons-chart-bar"
            variant="soft"
            color="purple"
            block
          >
            View Experiments
          </UButton>
          <UButton
            to="/chat"
            icon="i-heroicons-chat-bubble-left-right"
            variant="soft"
            color="orange"
            block
          >
            Chat with Data
          </UButton>
        </div>
      </UCard>

      <UCard>
        <template #header>
          <h3 class="text-lg font-semibold">Recent Activity</h3>
        </template>
        <div v-if="recentExperiments.length" class="space-y-3">
          <div
            v-for="exp in recentExperiments"
            :key="exp.id"
            class="flex items-center justify-between p-3 bg-gray-50 dark:bg-gray-800 rounded-lg"
          >
            <div>
              <p class="font-medium text-gray-900 dark:text-white">{{ exp.name }}</p>
              <p class="text-sm text-gray-500">{{ exp.task }} • {{ formatDate(exp.createdAt) }}</p>
            </div>
            <UBadge :color="getStatusColor(exp.status)">
              {{ exp.status }}
            </UBadge>
          </div>
        </div>
        <div v-else class="text-center py-8 text-gray-500">
          <UIcon name="i-heroicons-beaker" class="w-12 h-12 mx-auto mb-3" />
          <p>No experiments yet</p>
          <p class="text-sm">Start by uploading a dataset</p>
        </div>
      </UCard>
    </div>

    <!-- Suggestions -->
    <UCard v-if="suggestions.length">
      <template #header>
        <div class="flex items-center justify-between">
          <h3 class="text-lg font-semibold">Suggestions</h3>
          <UBadge color="blue">{{ suggestions.length }} items</UBadge>
        </div>
      </template>
      <div class="space-y-3">
        <div
          v-for="suggestion in suggestions.slice(0, 5)"
          :key="suggestion.id"
          class="flex items-start p-3 bg-gray-50 dark:bg-gray-800 rounded-lg"
        >
          <UBadge :color="getPriorityColor(suggestion.priority)" class="mr-3 mt-0.5">
            {{ suggestion.priority }}
          </UBadge>
          <div>
            <p class="font-medium text-gray-900 dark:text-white">{{ suggestion.title }}</p>
            <p class="text-sm text-gray-500">{{ suggestion.description }}</p>
          </div>
        </div>
      </div>
    </UCard>
  </div>
</template>

<script setup lang="ts">
// Fetch dashboard data
const { data: dashboardData } = await useFetch('/api/dashboard');

const stats = computed(() => [
  {
    name: 'Datasets',
    value: dashboardData.value?.datasets || 0,
    icon: 'i-heroicons-folder',
    bgColor: 'bg-blue-100 dark:bg-blue-900',
    iconColor: 'text-blue-600 dark:text-blue-400',
  },
  {
    name: 'Experiments',
    value: dashboardData.value?.experiments || 0,
    icon: 'i-heroicons-beaker',
    bgColor: 'bg-purple-100 dark:bg-purple-900',
    iconColor: 'text-purple-600 dark:text-purple-400',
  },
  {
    name: 'Models',
    value: dashboardData.value?.models || 0,
    icon: 'i-heroicons-cube',
    bgColor: 'bg-green-100 dark:bg-green-900',
    iconColor: 'text-green-600 dark:text-green-400',
  },
  {
    name: 'Completed',
    value: dashboardData.value?.completed || 0,
    icon: 'i-heroicons-check-circle',
    bgColor: 'bg-orange-100 dark:bg-orange-900',
    iconColor: 'text-orange-600 dark:text-orange-400',
  },
]);

const recentExperiments = computed(() => dashboardData.value?.recentExperiments || []);
const suggestions = computed(() => dashboardData.value?.suggestions || []);

function formatDate(date: string) {
  return new Date(date).toLocaleDateString();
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
</script>
