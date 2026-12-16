<template>
  <span
    :class="[
      'badge',
      badgeClass,
    ]"
  >
    <span v-if="showDot" class="w-1.5 h-1.5 rounded-full mr-1.5" :class="dotClass"></span>
    {{ label }}
  </span>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { ExperimentStatus } from '@/types'

const props = defineProps<{
  status: ExperimentStatus | string
  showDot?: boolean
}>()

const label = computed(() => {
  return props.status.charAt(0).toUpperCase() + props.status.slice(1)
})

const badgeClass = computed(() => {
  const classes: Record<string, string> = {
    completed: 'badge-success',
    running: 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200',
    pending: 'badge-warning',
    queued: 'badge-info',
    cancelling: 'badge-warning',
    interrupted: 'badge-warning',
    failed: 'badge-error',
  }
  return classes[props.status] || 'badge-info'
})

const dotClass = computed(() => {
  const classes: Record<string, string> = {
    completed: 'bg-green-500',
    running: 'bg-blue-500 animate-pulse',
    pending: 'bg-yellow-500',
    queued: 'bg-blue-500',
    cancelling: 'bg-yellow-500 animate-pulse',
    interrupted: 'bg-yellow-500',
    failed: 'bg-red-500',
  }
  return classes[props.status] || 'bg-gray-500'
})
</script>
