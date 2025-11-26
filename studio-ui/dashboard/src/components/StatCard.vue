<template>
  <div class="card p-6">
    <div class="flex items-center">
      <div
        :class="[
          'p-3 rounded-lg',
          bgColor,
        ]"
      >
        <component :is="icon" :class="['w-6 h-6', iconColor]" />
      </div>
      <div class="ml-4 flex-1">
        <p class="text-sm font-medium text-gray-500 dark:text-gray-400">{{ label }}</p>
        <p class="text-2xl font-semibold text-gray-900 dark:text-white mt-1">{{ value }}</p>
        <p v-if="change" class="text-sm mt-1" :class="changeColor">
          {{ change }}
        </p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  label: string
  value: string | number
  icon: any
  change?: string
  color?: 'blue' | 'green' | 'purple' | 'orange' | 'red'
}>()

const bgColor = computed(() => {
  const colors = {
    blue: 'bg-blue-100 dark:bg-blue-900',
    green: 'bg-green-100 dark:bg-green-900',
    purple: 'bg-purple-100 dark:bg-purple-900',
    orange: 'bg-orange-100 dark:bg-orange-900',
    red: 'bg-red-100 dark:bg-red-900',
  }
  return colors[props.color || 'blue']
})

const iconColor = computed(() => {
  const colors = {
    blue: 'text-blue-600 dark:text-blue-400',
    green: 'text-green-600 dark:text-green-400',
    purple: 'text-purple-600 dark:text-purple-400',
    orange: 'text-orange-600 dark:text-orange-400',
    red: 'text-red-600 dark:text-red-400',
  }
  return colors[props.color || 'blue']
})

const changeColor = computed(() => {
  if (!props.change) return ''
  return props.change.startsWith('+')
    ? 'text-green-600 dark:text-green-400'
    : 'text-red-600 dark:text-red-400'
})
</script>
