<template>
  <div
    @click="triggerFileInput"
    @dragover.prevent="isDragging = true"
    @dragleave.prevent="isDragging = false"
    @drop.prevent="handleDrop"
    :class="[
      'border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-all',
      isDragging
        ? 'border-primary-500 bg-primary-50 dark:bg-primary-900/20'
        : 'border-gray-300 dark:border-gray-600 hover:border-primary-400 dark:hover:border-primary-500',
    ]"
  >
    <input
      ref="fileInput"
      type="file"
      :accept="accept"
      class="hidden"
      @change="handleFileSelect"
    />

    <ArrowUpTrayIcon
      :class="[
        'w-12 h-12 mx-auto mb-3',
        isDragging ? 'text-primary-600 dark:text-primary-400' : 'text-gray-400',
      ]"
    />

    <p v-if="selectedFile" class="text-sm font-medium text-gray-900 dark:text-white">
      {{ selectedFile.name }}
    </p>
    <p v-else class="text-sm text-gray-500 dark:text-gray-400">
      Drop your {{ accept }} file here, or click to browse
    </p>
    <p class="text-xs text-gray-400 mt-2">
      {{ maxSizeMB }}MB max
    </p>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { ArrowUpTrayIcon } from '@heroicons/vue/24/outline'

const props = defineProps<{
  accept?: string
  maxSizeMB?: number
}>()

const emit = defineEmits<{
  (e: 'file-selected', file: File): void
}>()

const fileInput = ref<HTMLInputElement>()
const selectedFile = ref<File | null>(null)
const isDragging = ref(false)

const maxSize = (props.maxSizeMB || 100) * 1024 * 1024

function triggerFileInput() {
  fileInput.value?.click()
}

function handleFileSelect(event: Event) {
  const target = event.target as HTMLInputElement
  const file = target.files?.[0]
  if (file) {
    processFile(file)
  }
}

function handleDrop(event: DragEvent) {
  isDragging.value = false
  const file = event.dataTransfer?.files[0]
  if (file) {
    processFile(file)
  }
}

function processFile(file: File) {
  if (file.size > maxSize) {
    alert(`File size exceeds ${props.maxSizeMB}MB limit`)
    return
  }

  selectedFile.value = file
  emit('file-selected', file)
}
</script>
