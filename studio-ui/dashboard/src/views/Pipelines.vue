<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex items-center justify-between">
      <div>
        <h2 class="text-2xl font-bold">Pipelines</h2>
        <p class="text-gray-600 dark:text-gray-400 mt-1">
          Build and run ML pipelines
        </p>
      </div>
      <div class="flex items-center space-x-2">
        <button @click="showTemplateModal = true" class="btn btn-secondary">
          <DocumentDuplicateIcon class="w-5 h-5 mr-2" />
          From Template
        </button>
        <button @click="createNewPipeline" class="btn btn-primary">
          <PlusIcon class="w-5 h-5 mr-2" />
          New Pipeline
        </button>
      </div>
    </div>

    <!-- Pipeline List -->
    <div v-if="pipelines.length" class="grid gap-4">
      <div
        v-for="pipeline in pipelines"
        :key="pipeline.id"
        class="card p-6 hover:shadow-md transition-shadow"
      >
        <div class="flex items-center justify-between">
          <div class="flex items-center flex-1 min-w-0">
            <div class="p-3 bg-purple-100 dark:bg-purple-900 rounded-lg mr-4">
              <CubeTransparentIcon class="w-6 h-6 text-purple-600 dark:text-purple-400" />
            </div>
            <div class="flex-1 min-w-0">
              <h3 class="font-semibold text-gray-900 dark:text-white truncate">
                {{ pipeline.name }}
              </h3>
              <p class="text-sm text-gray-500 dark:text-gray-400">
                {{ pipeline.steps.length }} steps
                <span v-if="pipeline.tags?.length" class="ml-2">
                  <span
                    v-for="tag in pipeline.tags.slice(0, 3)"
                    :key="tag"
                    class="badge badge-info mr-1"
                  >
                    {{ tag }}
                  </span>
                </span>
              </p>
              <p class="text-xs text-gray-400 mt-1">
                {{ pipeline.description || 'No description' }}
              </p>
            </div>
          </div>
          <div class="flex items-center space-x-2">
            <button
              @click="editPipeline(pipeline)"
              class="p-2 text-gray-400 hover:text-primary-600 dark:hover:text-primary-400 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700"
              title="Edit"
            >
              <PencilIcon class="w-5 h-5" />
            </button>
            <button
              @click="runPipeline(pipeline)"
              class="p-2 text-gray-400 hover:text-green-600 dark:hover:text-green-400 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700"
              title="Run"
            >
              <PlayIcon class="w-5 h-5" />
            </button>
            <button
              @click="deletePipeline(pipeline)"
              class="p-2 text-gray-400 hover:text-red-600 dark:hover:text-red-400 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700"
              title="Delete"
            >
              <TrashIcon class="w-5 h-5" />
            </button>
          </div>
        </div>

        <!-- Steps preview -->
        <div class="mt-4 flex items-center overflow-x-auto pb-2">
          <div
            v-for="(step, index) in pipeline.steps"
            :key="step.id"
            class="flex items-center"
          >
            <div
              :class="[
                'px-3 py-1.5 rounded-lg text-xs font-medium whitespace-nowrap',
                getStepColor(step.step_type)
              ]"
            >
              {{ step.name }}
            </div>
            <ArrowRightIcon
              v-if="index < pipeline.steps.length - 1"
              class="w-4 h-4 mx-2 text-gray-400 flex-shrink-0"
            />
          </div>
        </div>
      </div>
    </div>

    <!-- Empty State -->
    <div v-else class="card p-12 text-center">
      <CubeTransparentIcon class="w-16 h-16 mx-auto text-gray-300 dark:text-gray-600 mb-4" />
      <h3 class="text-lg font-medium text-gray-900 dark:text-white mb-2">No pipelines yet</h3>
      <p class="text-gray-500 mb-4">Create a pipeline from a template or build your own</p>
      <div class="flex justify-center space-x-2">
        <button @click="showTemplateModal = true" class="btn btn-secondary">
          <DocumentDuplicateIcon class="w-5 h-5 mr-2" />
          From Template
        </button>
        <button @click="createNewPipeline" class="btn btn-primary">
          <PlusIcon class="w-5 h-5 mr-2" />
          New Pipeline
        </button>
      </div>
    </div>

    <!-- Template Modal -->
    <Teleport to="body">
      <div
        v-if="showTemplateModal"
        class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4"
        @click.self="showTemplateModal = false"
      >
        <div class="card p-6 max-w-lg w-full">
          <div class="flex items-center justify-between mb-4">
            <h3 class="text-lg font-semibold">Create from Template</h3>
            <button @click="showTemplateModal = false" class="text-gray-400 hover:text-gray-600">
              <XMarkIcon class="w-6 h-6" />
            </button>
          </div>

          <div class="space-y-3">
            <button
              v-for="template in templates"
              :key="template.name"
              @click="selectTemplate(template.name)"
              :class="[
                'w-full p-4 text-left rounded-lg border transition-colors',
                selectedTemplate === template.name
                  ? 'border-primary-500 bg-primary-50 dark:bg-primary-900/20'
                  : 'border-gray-200 dark:border-gray-700 hover:border-gray-300'
              ]"
            >
              <div class="font-medium">{{ formatTemplateName(template.name) }}</div>
              <div class="text-sm text-gray-500">{{ template.description }}</div>
            </button>
          </div>

          <div v-if="selectedTemplate" class="mt-4 space-y-4">
            <div>
              <label class="block text-sm font-medium mb-2">Pipeline Name</label>
              <input
                v-model="templateConfig.name"
                type="text"
                class="input"
                :placeholder="formatTemplateName(selectedTemplate)"
              />
            </div>
            <div>
              <label class="block text-sm font-medium mb-2">Target Column</label>
              <input
                v-model="templateConfig.target_column"
                type="text"
                class="input"
                placeholder="target"
              />
            </div>
            <div class="grid grid-cols-2 gap-4">
              <div>
                <label class="block text-sm font-medium mb-2">Trials</label>
                <input
                  v-model.number="templateConfig.n_trials"
                  type="number"
                  class="input"
                  min="10"
                  max="200"
                />
              </div>
              <div>
                <label class="block text-sm font-medium mb-2">Test Size</label>
                <input
                  v-model.number="templateConfig.test_size"
                  type="number"
                  class="input"
                  step="0.1"
                  min="0.1"
                  max="0.5"
                />
              </div>
            </div>
          </div>

          <div class="flex justify-end space-x-2 mt-6">
            <button @click="showTemplateModal = false" class="btn btn-secondary">Cancel</button>
            <button
              @click="createFromTemplate"
              :disabled="!selectedTemplate"
              class="btn btn-primary disabled:opacity-50"
            >
              Create Pipeline
            </button>
          </div>
        </div>
      </div>
    </Teleport>

    <!-- Pipeline Editor Modal -->
    <Teleport to="body">
      <div
        v-if="showEditorModal"
        class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4"
        @click.self="showEditorModal = false"
      >
        <div class="card p-6 max-w-4xl w-full max-h-[90vh] overflow-y-auto">
          <div class="flex items-center justify-between mb-4">
            <h3 class="text-lg font-semibold">
              {{ editingPipeline?.id ? 'Edit Pipeline' : 'New Pipeline' }}
            </h3>
            <button @click="showEditorModal = false" class="text-gray-400 hover:text-gray-600">
              <XMarkIcon class="w-6 h-6" />
            </button>
          </div>

          <div class="space-y-4">
            <!-- Basic info -->
            <div class="grid grid-cols-2 gap-4">
              <div>
                <label class="block text-sm font-medium mb-2">Name</label>
                <input v-model="editingPipeline.name" type="text" class="input" />
              </div>
              <div>
                <label class="block text-sm font-medium mb-2">Tags (comma-separated)</label>
                <input
                  :value="editingPipeline.tags?.join(', ')"
                  @input="editingPipeline.tags = $event.target.value.split(',').map(t => t.trim()).filter(Boolean)"
                  type="text"
                  class="input"
                  placeholder="classification, production"
                />
              </div>
            </div>
            <div>
              <label class="block text-sm font-medium mb-2">Description</label>
              <textarea v-model="editingPipeline.description" class="input" rows="2"></textarea>
            </div>

            <!-- Steps -->
            <div>
              <div class="flex items-center justify-between mb-2">
                <label class="block text-sm font-medium">Steps</label>
                <button @click="addStep" class="text-sm text-primary-600 hover:text-primary-700">
                  + Add Step
                </button>
              </div>

              <div class="space-y-2">
                <div
                  v-for="(step, index) in editingPipeline.steps"
                  :key="step.id"
                  class="card p-4 bg-gray-50 dark:bg-gray-800"
                >
                  <div class="flex items-start justify-between">
                    <div class="flex-1 grid grid-cols-3 gap-3">
                      <div>
                        <label class="block text-xs text-gray-500 mb-1">Name</label>
                        <input v-model="step.name" type="text" class="input text-sm" />
                      </div>
                      <div>
                        <label class="block text-xs text-gray-500 mb-1">Type</label>
                        <select v-model="step.step_type" class="input text-sm">
                          <option value="load_data">Load Data</option>
                          <option value="preprocess">Preprocess</option>
                          <option value="feature_engineering">Feature Engineering</option>
                          <option value="split_data">Split Data</option>
                          <option value="train_model">Train Model</option>
                          <option value="evaluate">Evaluate</option>
                          <option value="explain">Explain</option>
                          <option value="save_model">Save Model</option>
                          <option value="predict">Predict</option>
                          <option value="custom">Custom</option>
                        </select>
                      </div>
                      <div>
                        <label class="block text-xs text-gray-500 mb-1">Depends On</label>
                        <select
                          v-model="step.depends_on"
                          multiple
                          class="input text-sm"
                          style="min-height: 60px"
                        >
                          <option
                            v-for="otherStep in editingPipeline.steps.filter(s => s.id !== step.id)"
                            :key="otherStep.id"
                            :value="otherStep.id"
                          >
                            {{ otherStep.name }}
                          </option>
                        </select>
                      </div>
                    </div>
                    <button
                      @click="removeStep(index)"
                      class="ml-2 p-1 text-red-400 hover:text-red-600"
                    >
                      <TrashIcon class="w-4 h-4" />
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div class="flex justify-end space-x-2 mt-6">
            <button @click="showEditorModal = false" class="btn btn-secondary">Cancel</button>
            <button @click="savePipeline" class="btn btn-primary">
              Save Pipeline
            </button>
          </div>
        </div>
      </div>
    </Teleport>

    <!-- Run Modal -->
    <Teleport to="body">
      <div
        v-if="showRunModal"
        class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4"
        @click.self="showRunModal = false"
      >
        <div class="card p-6 max-w-lg w-full">
          <div class="flex items-center justify-between mb-4">
            <h3 class="text-lg font-semibold">Run Pipeline</h3>
            <button @click="showRunModal = false" class="text-gray-400 hover:text-gray-600">
              <XMarkIcon class="w-6 h-6" />
            </button>
          </div>

          <div class="space-y-4">
            <div>
              <label class="block text-sm font-medium mb-2">Dataset Path</label>
              <input
                v-model="runConfig.filepath"
                type="text"
                class="input"
                placeholder="/path/to/dataset.csv"
              />
            </div>
            <div>
              <label class="block text-sm font-medium mb-2">Target Column</label>
              <input
                v-model="runConfig.target_column"
                type="text"
                class="input"
                placeholder="target"
              />
            </div>
          </div>

          <!-- Run Progress -->
          <div v-if="runStatus" class="mt-4">
            <div class="flex items-center justify-between mb-2">
              <span class="text-sm font-medium">
                {{ runStatus.status === 'running' ? 'Running...' : runStatus.status }}
              </span>
              <span class="text-sm text-gray-500">{{ runStatus.progress?.toFixed(0) }}%</span>
            </div>
            <div class="h-2 bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
              <div
                class="h-full bg-primary-600 transition-all duration-300"
                :style="{ width: `${runStatus.progress || 0}%` }"
              ></div>
            </div>

            <!-- Step results -->
            <div v-if="runStatus.step_results" class="mt-4 space-y-2">
              <div
                v-for="(result, stepId) in runStatus.step_results"
                :key="stepId"
                class="flex items-center justify-between text-sm"
              >
                <span>{{ stepId }}</span>
                <span :class="getStatusColor(result.status)">{{ result.status }}</span>
              </div>
            </div>
          </div>

          <div class="flex justify-end space-x-2 mt-6">
            <button @click="showRunModal = false" class="btn btn-secondary">Close</button>
            <button
              @click="executeRun"
              :disabled="runStatus?.status === 'running'"
              class="btn btn-primary disabled:opacity-50"
            >
              <PlayIcon class="w-5 h-5 mr-2" />
              Run
            </button>
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, reactive } from 'vue'
import { useUIStore } from '@/stores/ui'
import api from '@/services/api'
import {
  PlusIcon,
  DocumentDuplicateIcon,
  CubeTransparentIcon,
  PencilIcon,
  PlayIcon,
  TrashIcon,
  ArrowRightIcon,
  XMarkIcon,
} from '@heroicons/vue/24/outline'

interface PipelineStep {
  id: string
  name: string
  step_type: string
  config: Record<string, any>
  depends_on: string[]
  description: string
  optional: boolean
}

interface Pipeline {
  id: string
  name: string
  description: string
  steps: PipelineStep[]
  config: Record<string, any>
  tags: string[]
  status: string
}

const uiStore = useUIStore()

const pipelines = ref<Pipeline[]>([])
const templates = ref<{ name: string; description: string }[]>([])

const showTemplateModal = ref(false)
const showEditorModal = ref(false)
const showRunModal = ref(false)

const selectedTemplate = ref('')
const templateConfig = reactive({
  name: '',
  target_column: 'target',
  n_trials: 50,
  test_size: 0.2,
})

const editingPipeline = reactive<Pipeline>({
  id: '',
  name: '',
  description: '',
  steps: [],
  config: {},
  tags: [],
  status: 'draft',
})

const runningPipeline = ref<Pipeline | null>(null)
const runConfig = reactive({
  filepath: '',
  target_column: 'target',
})
const runStatus = ref<any>(null)

async function loadPipelines() {
  try {
    const response = await api.get('/pipelines')
    pipelines.value = response.data.pipelines
  } catch (error) {
    console.error('Failed to load pipelines:', error)
  }
}

async function loadTemplates() {
  try {
    const response = await api.get('/pipelines/templates')
    templates.value = response.data.templates
  } catch (error) {
    console.error('Failed to load templates:', error)
  }
}

function formatTemplateName(name: string): string {
  return name.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())
}

function selectTemplate(name: string) {
  selectedTemplate.value = name
  templateConfig.name = formatTemplateName(name)
}

async function createFromTemplate() {
  try {
    const response = await api.post('/pipelines/from-template', {
      template_name: selectedTemplate.value,
      ...templateConfig,
    })

    pipelines.value.push(response.data.pipeline)
    showTemplateModal.value = false
    selectedTemplate.value = ''

    uiStore.addNotification({
      type: 'success',
      title: 'Pipeline created',
      message: `${templateConfig.name} has been created`,
    })
  } catch (error: any) {
    uiStore.addNotification({
      type: 'error',
      title: 'Failed to create pipeline',
      message: error.response?.data?.detail || 'Unknown error',
    })
  }
}

function createNewPipeline() {
  Object.assign(editingPipeline, {
    id: '',
    name: 'New Pipeline',
    description: '',
    steps: [],
    config: {},
    tags: [],
    status: 'draft',
  })
  showEditorModal.value = true
}

function editPipeline(pipeline: Pipeline) {
  Object.assign(editingPipeline, JSON.parse(JSON.stringify(pipeline)))
  showEditorModal.value = true
}

function addStep() {
  const id = `step_${Date.now()}`
  editingPipeline.steps.push({
    id,
    name: 'New Step',
    step_type: 'custom',
    config: {},
    depends_on: [],
    description: '',
    optional: false,
  })
}

function removeStep(index: number) {
  const removedId = editingPipeline.steps[index].id
  editingPipeline.steps.splice(index, 1)

  // Remove from dependencies
  for (const step of editingPipeline.steps) {
    step.depends_on = step.depends_on.filter(d => d !== removedId)
  }
}

async function savePipeline() {
  try {
    if (editingPipeline.id) {
      await api.put(`/pipelines/${editingPipeline.id}`, editingPipeline)
    } else {
      const response = await api.post('/pipelines', editingPipeline)
      editingPipeline.id = response.data.id
    }

    await loadPipelines()
    showEditorModal.value = false

    uiStore.addNotification({
      type: 'success',
      title: 'Pipeline saved',
      message: `${editingPipeline.name} has been saved`,
    })
  } catch (error: any) {
    uiStore.addNotification({
      type: 'error',
      title: 'Failed to save pipeline',
      message: error.response?.data?.detail || 'Unknown error',
    })
  }
}

async function deletePipeline(pipeline: Pipeline) {
  if (!confirm(`Delete "${pipeline.name}"? This cannot be undone.`)) return

  try {
    await api.delete(`/pipelines/${pipeline.id}`)
    pipelines.value = pipelines.value.filter(p => p.id !== pipeline.id)

    uiStore.addNotification({
      type: 'success',
      title: 'Pipeline deleted',
      message: `${pipeline.name} has been deleted`,
    })
  } catch (error) {
    uiStore.addNotification({
      type: 'error',
      title: 'Failed to delete pipeline',
      message: 'An error occurred',
    })
  }
}

function runPipeline(pipeline: Pipeline) {
  runningPipeline.value = pipeline
  runStatus.value = null
  showRunModal.value = true
}

async function executeRun() {
  if (!runningPipeline.value) return

  try {
    runStatus.value = { status: 'running', progress: 0 }

    const response = await api.post(`/pipelines/${runningPipeline.value.id}/run`, {
      filepath: runConfig.filepath,
      target_column: runConfig.target_column,
    })

    runStatus.value = response.data.result

    uiStore.addNotification({
      type: runStatus.value.status === 'completed' ? 'success' : 'error',
      title: runStatus.value.status === 'completed' ? 'Pipeline completed' : 'Pipeline failed',
      message: runStatus.value.error || 'Pipeline execution finished',
    })
  } catch (error: any) {
    runStatus.value = { status: 'failed', error: error.message }
    uiStore.addNotification({
      type: 'error',
      title: 'Pipeline failed',
      message: error.response?.data?.detail || 'Unknown error',
    })
  }
}

function getStepColor(stepType: string): string {
  const colors: Record<string, string> = {
    load_data: 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200',
    preprocess: 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-200',
    feature_engineering: 'bg-orange-100 text-orange-800 dark:bg-orange-900 dark:text-orange-200',
    split_data: 'bg-purple-100 text-purple-800 dark:bg-purple-900 dark:text-purple-200',
    train_model: 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200',
    evaluate: 'bg-cyan-100 text-cyan-800 dark:bg-cyan-900 dark:text-cyan-200',
    explain: 'bg-pink-100 text-pink-800 dark:bg-pink-900 dark:text-pink-200',
    save_model: 'bg-indigo-100 text-indigo-800 dark:bg-indigo-900 dark:text-indigo-200',
    predict: 'bg-teal-100 text-teal-800 dark:bg-teal-900 dark:text-teal-200',
    custom: 'bg-gray-100 text-gray-800 dark:bg-gray-900 dark:text-gray-200',
  }
  return colors[stepType] || colors.custom
}

function getStatusColor(status: string): string {
  const colors: Record<string, string> = {
    completed: 'text-green-600',
    running: 'text-blue-600',
    pending: 'text-gray-600',
    failed: 'text-red-600',
    skipped: 'text-yellow-600',
  }
  return colors[status] || 'text-gray-600'
}

onMounted(() => {
  loadPipelines()
  loadTemplates()
})
</script>
