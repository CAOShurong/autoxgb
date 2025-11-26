<template>
  <div class="h-[calc(100vh-8rem)] flex gap-4">
    <!-- Sessions Sidebar -->
    <div class="w-64 flex flex-col card p-4">
      <div class="mb-4">
        <button @click="createNewSession" class="btn btn-primary w-full btn-sm">
          <PlusIcon class="w-4 h-4 mr-2" />
          New Chat
        </button>
      </div>

      <div class="flex-1 overflow-y-auto space-y-2">
        <button
          v-for="session in chatStore.sessions"
          :key="session.id"
          @click="selectSession(session)"
          :class="[
            'w-full text-left p-3 rounded-lg transition-colors',
            chatStore.currentSession?.id === session.id
              ? 'bg-primary-100 dark:bg-primary-900 text-primary-900 dark:text-primary-100'
              : 'hover:bg-gray-100 dark:hover:bg-gray-700',
          ]"
        >
          <div class="flex items-center justify-between mb-1">
            <span class="text-sm font-medium truncate">
              {{ session.title || 'New Chat' }}
            </span>
            <button
              @click.stop="deleteSession(session)"
              class="p-1 hover:text-red-600 dark:hover:text-red-400"
            >
              <TrashIcon class="w-4 h-4" />
            </button>
          </div>
          <p class="text-xs text-gray-500 dark:text-gray-400">
            {{ formatDate(session.createdAt) }}
          </p>
        </button>
      </div>

      <div v-if="!chatStore.sessions.length && !chatStore.loading" class="text-center py-8">
        <ChatBubbleLeftIcon class="w-12 h-12 mx-auto text-gray-300 dark:text-gray-600 mb-2" />
        <p class="text-sm text-gray-500">No chats yet</p>
      </div>
    </div>

    <!-- Chat Area -->
    <div class="flex-1 flex flex-col card">
      <!-- Header -->
      <div v-if="chatStore.currentSession" class="border-b border-gray-200 dark:border-gray-700 p-4">
        <div class="flex items-center justify-between">
          <div>
            <h3 class="font-semibold">{{ chatStore.currentSession.title || 'New Chat' }}</h3>
            <p v-if="chatStore.currentSession.datasetId" class="text-sm text-gray-500">
              Dataset: {{ getDatasetName(chatStore.currentSession.datasetId) }}
            </p>
          </div>
          <div class="flex items-center space-x-2">
            <select
              v-model="selectedDatasetId"
              @change="updateSessionDataset"
              class="input input-sm"
            >
              <option :value="null">No dataset</option>
              <option v-for="dataset in datasetsStore.datasets" :key="dataset.id" :value="dataset.id">
                {{ dataset.name }}
              </option>
            </select>
          </div>
        </div>
      </div>

      <!-- Messages -->
      <div
        ref="messagesContainer"
        class="flex-1 overflow-y-auto p-4 space-y-4"
      >
        <!-- Empty State -->
        <div v-if="!chatStore.currentSession" class="h-full flex items-center justify-center">
          <div class="text-center">
            <ChatBubbleLeftRightIcon class="w-16 h-16 mx-auto text-gray-300 dark:text-gray-600 mb-4" />
            <h3 class="text-lg font-medium text-gray-900 dark:text-white mb-2">
              Welcome to AutoXGBoost Chat
            </h3>
            <p class="text-gray-500 mb-4">Start a new conversation to get assistance</p>
            <button @click="createNewSession" class="btn btn-primary">
              <PlusIcon class="w-5 h-5 mr-2" />
              New Chat
            </button>
          </div>
        </div>

        <!-- Messages List -->
        <div
          v-for="message in chatStore.messages"
          :key="message.id"
          :class="[
            'flex',
            message.role === 'user' ? 'justify-end' : 'justify-start',
          ]"
        >
          <div
            :class="[
              'max-w-[70%] rounded-lg p-4',
              message.role === 'user'
                ? 'bg-primary-600 text-white'
                : 'bg-gray-100 dark:bg-gray-700',
            ]"
          >
            <div class="flex items-start space-x-2 mb-1">
              <UserCircleIcon v-if="message.role === 'user'" class="w-5 h-5 flex-shrink-0" />
              <CpuChipIcon v-else class="w-5 h-5 flex-shrink-0" />
              <div class="flex-1 min-w-0">
                <p class="text-sm whitespace-pre-wrap break-words">{{ message.content }}</p>
              </div>
            </div>
            <p
              :class="[
                'text-xs mt-2',
                message.role === 'user' ? 'text-primary-100' : 'text-gray-500',
              ]"
            >
              {{ formatTime(message.timestamp) }}
            </p>

            <!-- Action Buttons -->
            <div v-if="message.actions && message.actions.length" class="mt-3 flex flex-wrap gap-2">
              <button
                v-for="action in message.actions"
                :key="action.label"
                @click="executeAction(action)"
                class="btn btn-sm bg-white dark:bg-gray-800 text-gray-900 dark:text-white hover:bg-gray-50 dark:hover:bg-gray-600"
              >
                {{ action.label }}
              </button>
            </div>
          </div>
        </div>

        <!-- Typing Indicator -->
        <div v-if="sending" class="flex justify-start">
          <div class="bg-gray-100 dark:bg-gray-700 rounded-lg p-4">
            <div class="flex space-x-2">
              <div class="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
              <div class="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style="animation-delay: 0.2s"></div>
              <div class="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style="animation-delay: 0.4s"></div>
            </div>
          </div>
        </div>
      </div>

      <!-- Quick Prompts -->
      <div
        v-if="chatStore.currentSession && !chatStore.messages.length"
        class="border-t border-gray-200 dark:border-gray-700 p-4"
      >
        <p class="text-sm text-gray-500 mb-2">Quick prompts:</p>
        <div class="flex flex-wrap gap-2">
          <button
            v-for="prompt in quickPrompts"
            :key="prompt"
            @click="sendQuickPrompt(prompt)"
            class="btn btn-secondary btn-sm"
          >
            {{ prompt }}
          </button>
        </div>
      </div>

      <!-- Input Area -->
      <div
        v-if="chatStore.currentSession"
        class="border-t border-gray-200 dark:border-gray-700 p-4"
      >
        <form @submit.prevent="sendMessage" class="flex space-x-2">
          <input
            v-model="messageInput"
            type="text"
            class="input flex-1"
            placeholder="Type your message..."
            :disabled="sending"
          />
          <button
            type="submit"
            :disabled="!messageInput.trim() || sending"
            class="btn btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <PaperAirplaneIcon class="w-5 h-5" />
          </button>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick, watch } from 'vue'
import { formatDistanceToNow } from 'date-fns'
import { useChatStore } from '@/stores/chat'
import { useDatasetsStore } from '@/stores/datasets'
import { useUIStore } from '@/stores/ui'
import { useRouter } from 'vue-router'
import type { ChatSession, ChatAction } from '@/types'
import {
  PlusIcon,
  PaperAirplaneIcon,
  TrashIcon,
  ChatBubbleLeftIcon,
  ChatBubbleLeftRightIcon,
  UserCircleIcon,
  CpuChipIcon,
} from '@heroicons/vue/24/outline'

const chatStore = useChatStore()
const datasetsStore = useDatasetsStore()
const uiStore = useUIStore()
const router = useRouter()

const messageInput = ref('')
const sending = ref(false)
const messagesContainer = ref<HTMLElement>()
const selectedDatasetId = ref<number | null>(null)

const quickPrompts = [
  'Analyze my dataset',
  'Train a classification model',
  'Show me feature importance',
  'What are the best hyperparameters?',
  'Compare my experiments',
]

async function createNewSession() {
  try {
    await chatStore.createSession()
    selectedDatasetId.value = null
  } catch (error) {
    uiStore.addNotification({
      type: 'error',
      title: 'Failed to create session',
      message: 'Could not create new chat session',
    })
  }
}

function selectSession(session: ChatSession) {
  chatStore.setCurrentSession(session)
  selectedDatasetId.value = session.datasetId || null
}

async function deleteSession(session: ChatSession) {
  if (!confirm('Delete this chat session?')) return

  try {
    await chatStore.deleteSession(session.id)
    uiStore.addNotification({
      type: 'success',
      title: 'Session deleted',
      message: 'Chat session has been deleted',
    })
  } catch (error) {
    uiStore.addNotification({
      type: 'error',
      title: 'Delete failed',
      message: 'Failed to delete session',
    })
  }
}

async function sendMessage() {
  if (!messageInput.value.trim() || !chatStore.currentSession) return

  const content = messageInput.value
  messageInput.value = ''
  sending.value = true

  try {
    await chatStore.sendMessage(chatStore.currentSession.id, content)
    scrollToBottom()
  } catch (error: any) {
    uiStore.addNotification({
      type: 'error',
      title: 'Failed to send message',
      message: error.message || 'Could not send message',
    })
  } finally {
    sending.value = false
  }
}

function sendQuickPrompt(prompt: string) {
  messageInput.value = prompt
  sendMessage()
}

async function updateSessionDataset() {
  // This would update the session context with the selected dataset
  // Implementation depends on API
}

function executeAction(action: ChatAction) {
  switch (action.type) {
    case 'navigate':
      router.push(action.value)
      break
    case 'train':
      router.push(`/training?dataset=${action.value}`)
      break
    case 'analyze':
      // Trigger analysis
      break
    default:
      console.warn('Unknown action type:', action.type)
  }
}

function getDatasetName(datasetId: number): string {
  const dataset = datasetsStore.datasets.find((d) => d.id === datasetId)
  return dataset?.name || 'Unknown'
}

function formatDate(date: string) {
  return formatDistanceToNow(new Date(date), { addSuffix: true })
}

function formatTime(timestamp: string) {
  return new Date(timestamp).toLocaleTimeString()
}

function scrollToBottom() {
  nextTick(() => {
    if (messagesContainer.value) {
      messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
    }
  })
}

watch(
  () => chatStore.messages.length,
  () => {
    scrollToBottom()
  }
)

onMounted(async () => {
  await Promise.all([
    chatStore.fetchSessions(),
    datasetsStore.fetchDatasets(),
  ])

  // Auto-select first session if available
  if (chatStore.sessions.length && !chatStore.currentSession) {
    selectSession(chatStore.sessions[0])
  }
})
</script>
