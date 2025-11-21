<template>
  <div>
    <!-- Header -->
    <div class="flex items-center justify-between mb-8">
      <div>
        <h1 class="text-3xl font-bold text-gray-900 dark:text-white">Datasets</h1>
        <p class="mt-1 text-gray-500 dark:text-gray-400">
          Manage your datasets for training
        </p>
      </div>
      <UButton
        icon="i-heroicons-arrow-up-tray"
        @click="showUploadModal = true"
      >
        Upload Dataset
      </UButton>
    </div>

    <!-- Dataset List -->
    <div v-if="datasets?.length" class="grid gap-4">
      <UCard v-for="dataset in datasets" :key="dataset.id">
        <div class="flex items-center justify-between">
          <div class="flex items-center">
            <div class="p-3 bg-blue-100 dark:bg-blue-900 rounded-lg mr-4">
              <UIcon name="i-heroicons-document-text" class="w-6 h-6 text-blue-600 dark:text-blue-400" />
            </div>
            <div>
              <h3 class="font-semibold text-gray-900 dark:text-white">{{ dataset.name }}</h3>
              <p class="text-sm text-gray-500">
                {{ dataset.rows.toLocaleString() }} rows × {{ dataset.columns }} columns
                • {{ formatFileSize(dataset.fileSize) }}
              </p>
              <p class="text-xs text-gray-400">
                Uploaded {{ formatDate(dataset.uploadedAt) }}
              </p>
            </div>
          </div>
          <div class="flex items-center space-x-2">
            <UButton
              variant="ghost"
              icon="i-heroicons-eye"
              @click="previewDataset(dataset)"
            />
            <UButton
              variant="ghost"
              color="green"
              icon="i-heroicons-play"
              @click="trainWithDataset(dataset)"
            />
            <UDropdown :items="getDatasetActions(dataset)">
              <UButton variant="ghost" icon="i-heroicons-ellipsis-vertical" />
            </UDropdown>
          </div>
        </div>
      </UCard>
    </div>

    <!-- Empty State -->
    <UCard v-else>
      <div class="text-center py-12">
        <UIcon name="i-heroicons-folder" class="w-16 h-16 mx-auto text-gray-300 dark:text-gray-600 mb-4" />
        <h3 class="text-lg font-medium text-gray-900 dark:text-white mb-2">No datasets yet</h3>
        <p class="text-gray-500 mb-4">Upload a CSV or Parquet file to get started</p>
        <UButton icon="i-heroicons-arrow-up-tray" @click="showUploadModal = true">
          Upload Dataset
        </UButton>
      </div>
    </UCard>

    <!-- Upload Modal -->
    <UModal v-model="showUploadModal">
      <UCard>
        <template #header>
          <h3 class="text-lg font-semibold">Upload Dataset</h3>
        </template>

        <div class="space-y-4">
          <UFormGroup label="Dataset Name">
            <UInput v-model="uploadForm.name" placeholder="My Dataset" />
          </UFormGroup>

          <UFormGroup label="File">
            <div
              class="border-2 border-dashed border-gray-300 dark:border-gray-600 rounded-lg p-8 text-center cursor-pointer hover:border-primary-500 transition-colors"
              @click="triggerFileInput"
              @dragover.prevent
              @drop.prevent="handleFileDrop"
            >
              <input
                ref="fileInput"
                type="file"
                accept=".csv,.parquet"
                class="hidden"
                @change="handleFileSelect"
              />
              <UIcon name="i-heroicons-cloud-arrow-up" class="w-12 h-12 mx-auto text-gray-400 mb-3" />
              <p v-if="uploadForm.file" class="text-sm font-medium">
                {{ uploadForm.file.name }}
              </p>
              <p v-else class="text-sm text-gray-500">
                Drop your CSV or Parquet file here, or click to browse
              </p>
            </div>
          </UFormGroup>

          <UFormGroup label="Description (optional)">
            <UTextarea v-model="uploadForm.description" placeholder="Describe your dataset..." />
          </UFormGroup>
        </div>

        <template #footer>
          <div class="flex justify-end space-x-2">
            <UButton variant="ghost" @click="showUploadModal = false">Cancel</UButton>
            <UButton
              :loading="uploading"
              :disabled="!uploadForm.file"
              @click="uploadDataset"
            >
              Upload
            </UButton>
          </div>
        </template>
      </UCard>
    </UModal>

    <!-- Preview Modal -->
    <UModal v-model="showPreviewModal" :ui="{ width: 'max-w-4xl' }">
      <UCard v-if="selectedDataset">
        <template #header>
          <h3 class="text-lg font-semibold">{{ selectedDataset.name }}</h3>
        </template>

        <div class="space-y-4">
          <!-- Stats -->
          <div class="grid grid-cols-3 gap-4">
            <div class="p-3 bg-gray-50 dark:bg-gray-800 rounded-lg">
              <p class="text-sm text-gray-500">Rows</p>
              <p class="text-xl font-semibold">{{ selectedDataset.rows.toLocaleString() }}</p>
            </div>
            <div class="p-3 bg-gray-50 dark:bg-gray-800 rounded-lg">
              <p class="text-sm text-gray-500">Columns</p>
              <p class="text-xl font-semibold">{{ selectedDataset.columns }}</p>
            </div>
            <div class="p-3 bg-gray-50 dark:bg-gray-800 rounded-lg">
              <p class="text-sm text-gray-500">Size</p>
              <p class="text-xl font-semibold">{{ formatFileSize(selectedDataset.fileSize) }}</p>
            </div>
          </div>

          <!-- Columns -->
          <div>
            <h4 class="font-medium mb-2">Columns</h4>
            <div class="flex flex-wrap gap-2">
              <UBadge
                v-for="(type, col) in JSON.parse(selectedDataset.columnTypes)"
                :key="col"
                :color="getTypeColor(type)"
              >
                {{ col }}: {{ type }}
              </UBadge>
            </div>
          </div>
        </div>
      </UCard>
    </UModal>
  </div>
</template>

<script setup lang="ts">
const router = useRouter();

// Fetch datasets
const { data: datasets, refresh } = await useFetch('/api/datasets');

// State
const showUploadModal = ref(false);
const showPreviewModal = ref(false);
const selectedDataset = ref<any>(null);
const uploading = ref(false);
const fileInput = ref<HTMLInputElement>();

const uploadForm = reactive({
  name: '',
  file: null as File | null,
  description: '',
});

// Methods
function formatFileSize(bytes: number) {
  if (bytes < 1024) return bytes + ' B';
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
}

function formatDate(date: string) {
  return new Date(date).toLocaleDateString();
}

function getTypeColor(type: string) {
  const colors: Record<string, string> = {
    int64: 'blue',
    float64: 'green',
    object: 'purple',
    datetime64: 'orange',
    bool: 'red',
  };
  return colors[type] || 'gray';
}

function triggerFileInput() {
  fileInput.value?.click();
}

function handleFileSelect(event: Event) {
  const target = event.target as HTMLInputElement;
  if (target.files?.[0]) {
    uploadForm.file = target.files[0];
    if (!uploadForm.name) {
      uploadForm.name = target.files[0].name.replace(/\.[^/.]+$/, '');
    }
  }
}

function handleFileDrop(event: DragEvent) {
  const file = event.dataTransfer?.files[0];
  if (file) {
    uploadForm.file = file;
    if (!uploadForm.name) {
      uploadForm.name = file.name.replace(/\.[^/.]+$/, '');
    }
  }
}

async function uploadDataset() {
  if (!uploadForm.file) return;

  uploading.value = true;
  try {
    const formData = new FormData();
    formData.append('file', uploadForm.file);
    formData.append('name', uploadForm.name);
    formData.append('description', uploadForm.description);

    await $fetch('/api/datasets', {
      method: 'POST',
      body: formData,
    });

    showUploadModal.value = false;
    uploadForm.name = '';
    uploadForm.file = null;
    uploadForm.description = '';
    await refresh();
  } catch (error) {
    console.error('Upload failed:', error);
  } finally {
    uploading.value = false;
  }
}

function previewDataset(dataset: any) {
  selectedDataset.value = dataset;
  showPreviewModal.value = true;
}

function trainWithDataset(dataset: any) {
  router.push(`/training?dataset=${dataset.id}`);
}

function getDatasetActions(dataset: any) {
  return [
    [
      {
        label: 'Analyze',
        icon: 'i-heroicons-magnifying-glass',
        click: () => analyzeDataset(dataset),
      },
      {
        label: 'Download',
        icon: 'i-heroicons-arrow-down-tray',
        click: () => downloadDataset(dataset),
      },
    ],
    [
      {
        label: 'Delete',
        icon: 'i-heroicons-trash',
        click: () => deleteDataset(dataset),
      },
    ],
  ];
}

async function analyzeDataset(dataset: any) {
  await $fetch(`/api/datasets/${dataset.id}/analyze`, { method: 'POST' });
  await refresh();
}

async function downloadDataset(dataset: any) {
  window.open(`/api/datasets/${dataset.id}/download`, '_blank');
}

async function deleteDataset(dataset: any) {
  if (confirm(`Delete "${dataset.name}"?`)) {
    await $fetch(`/api/datasets/${dataset.id}`, { method: 'DELETE' });
    await refresh();
  }
}
</script>
