<template>
  <div>
    <!-- Header -->
    <div class="mb-8">
      <h1 class="text-3xl font-bold text-gray-900 dark:text-white">Models</h1>
      <p class="mt-1 text-gray-500 dark:text-gray-400">
        Manage your trained models
      </p>
    </div>

    <!-- Models List -->
    <div v-if="models?.length" class="grid gap-4">
      <UCard v-for="model in models" :key="model.id">
        <div class="flex items-center justify-between">
          <div class="flex items-center">
            <div class="p-3 bg-green-100 dark:bg-green-900 rounded-lg mr-4">
              <UIcon name="i-heroicons-cube" class="w-6 h-6 text-green-600 dark:text-green-400" />
            </div>
            <div>
              <h3 class="font-semibold text-gray-900 dark:text-white">{{ model.name }}</h3>
              <p class="text-sm text-gray-500">
                Version {{ model.version }} • {{ formatFileSize(model.fileSize) }}
              </p>
              <p class="text-xs text-gray-400">
                Created {{ formatDate(model.createdAt) }}
              </p>
            </div>
          </div>
          <div class="flex items-center space-x-2">
            <UBadge v-if="model.isActive" color="green">Active</UBadge>
            <UButton
              variant="ghost"
              icon="i-heroicons-arrow-down-tray"
              @click="downloadModel(model)"
            />
            <UDropdown :items="getModelActions(model)">
              <UButton variant="ghost" icon="i-heroicons-ellipsis-vertical" />
            </UDropdown>
          </div>
        </div>
      </UCard>
    </div>

    <!-- Empty State -->
    <UCard v-else>
      <div class="text-center py-12">
        <UIcon name="i-heroicons-cube" class="w-16 h-16 mx-auto text-gray-300 dark:text-gray-600 mb-4" />
        <h3 class="text-lg font-medium text-gray-900 dark:text-white mb-2">No models yet</h3>
        <p class="text-gray-500 mb-4">Models are created when training completes</p>
        <UButton to="/training" icon="i-heroicons-play">
          Start Training
        </UButton>
      </div>
    </UCard>
  </div>
</template>

<script setup lang="ts">
// Fetch models
const { data: models, refresh } = await useFetch('/api/models');

// Methods
function formatFileSize(bytes: number) {
  if (bytes < 1024) return bytes + ' B';
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
}

function formatDate(date: string) {
  return new Date(date).toLocaleDateString();
}

function downloadModel(model: any) {
  window.open(`/api/models/${model.id}/download`, '_blank');
}

function getModelActions(model: any) {
  return [
    [
      {
        label: model.isActive ? 'Deactivate' : 'Activate',
        icon: model.isActive ? 'i-heroicons-x-circle' : 'i-heroicons-check-circle',
        click: () => toggleActive(model),
      },
    ],
    [
      {
        label: 'Delete',
        icon: 'i-heroicons-trash',
        click: () => deleteModel(model),
      },
    ],
  ];
}

async function toggleActive(model: any) {
  await $fetch(`/api/models/${model.id}/active`, {
    method: 'PATCH',
    body: { isActive: !model.isActive },
  });
  await refresh();
}

async function deleteModel(model: any) {
  if (confirm(`Delete "${model.name}"?`)) {
    await $fetch(`/api/models/${model.id}`, { method: 'DELETE' });
    await refresh();
  }
}
</script>
