<template>
  <div class="flex flex-col h-[calc(100vh-8rem)]">
    <!-- Header -->
    <div class="mb-4">
      <h1 class="text-3xl font-bold text-gray-900 dark:text-white">Chat</h1>
      <p class="mt-1 text-gray-500 dark:text-gray-400">
        Chat with your data using natural language
      </p>
    </div>

    <!-- Chat Container -->
    <div class="flex-1 flex gap-6">
      <!-- Messages -->
      <div class="flex-1 flex flex-col">
        <UCard class="flex-1 flex flex-col">
          <!-- Messages Area -->
          <div ref="messagesContainer" class="flex-1 overflow-y-auto p-4 space-y-4">
            <div
              v-for="message in messages"
              :key="message.id"
              :class="[
                'flex',
                message.role === 'user' ? 'justify-end' : 'justify-start'
              ]"
            >
              <div
                :class="[
                  'max-w-[80%] rounded-lg p-4',
                  message.role === 'user'
                    ? 'bg-primary-100 dark:bg-primary-900 text-primary-900 dark:text-primary-100'
                    : 'bg-gray-100 dark:bg-gray-800'
                ]"
              >
                <p class="whitespace-pre-wrap">{{ message.content }}</p>
                <div v-if="message.actions" class="mt-3 flex flex-wrap gap-2">
                  <UButton
                    v-for="action in message.actions"
                    :key="action.label"
                    size="xs"
                    variant="soft"
                    @click="executeAction(action)"
                  >
                    {{ action.label }}
                  </UButton>
                </div>
                <p class="text-xs text-gray-500 mt-2">
                  {{ formatTime(message.createdAt) }}
                </p>
              </div>
            </div>

            <!-- Typing Indicator -->
            <div v-if="thinking" class="flex justify-start">
              <div class="bg-gray-100 dark:bg-gray-800 rounded-lg p-4">
                <div class="flex space-x-2">
                  <div class="w-2 h-2 bg-gray-400 rounded-full animate-bounce" />
                  <div class="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style="animation-delay: 0.1s" />
                  <div class="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style="animation-delay: 0.2s" />
                </div>
              </div>
            </div>
          </div>

          <!-- Input Area -->
          <div class="border-t border-gray-200 dark:border-gray-700 p-4">
            <div class="flex gap-2">
              <UInput
                v-model="inputMessage"
                class="flex-1"
                placeholder="Ask about your data..."
                @keyup.enter="sendMessage"
              />
              <UButton
                icon="i-heroicons-paper-airplane"
                :loading="thinking"
                :disabled="!inputMessage.trim()"
                @click="sendMessage"
              />
            </div>

            <!-- Quick Actions -->
            <div class="mt-3 flex flex-wrap gap-2">
              <UButton
                v-for="prompt in quickPrompts"
                :key="prompt"
                size="xs"
                variant="outline"
                @click="inputMessage = prompt; sendMessage()"
              >
                {{ prompt }}
              </UButton>
            </div>
          </div>
        </UCard>
      </div>

      <!-- Context Panel -->
      <div class="w-80 space-y-4">
        <!-- Dataset Context -->
        <UCard>
          <template #header>
            <h3 class="font-semibold">Context</h3>
          </template>

          <div class="space-y-3">
            <UFormGroup label="Dataset">
              <USelectMenu
                v-model="contextDatasetId"
                :options="datasetOptions"
                placeholder="Select dataset"
                option-attribute="label"
                value-attribute="value"
              />
            </UFormGroup>

            <UFormGroup label="Target Column">
              <USelectMenu
                v-model="contextTarget"
                :options="columnOptions"
                placeholder="Select target"
                :disabled="!contextDatasetId"
              />
            </UFormGroup>

            <UFormGroup label="Timestamp">
              <USelectMenu
                v-model="contextTimestamp"
                :options="columnOptions"
                placeholder="Select timestamp (optional)"
                :disabled="!contextDatasetId"
              />
            </UFormGroup>
          </div>
        </UCard>

        <!-- Session -->
        <UCard>
          <template #header>
            <div class="flex items-center justify-between">
              <h3 class="font-semibold">Session</h3>
              <UButton
                size="xs"
                variant="ghost"
                icon="i-heroicons-trash"
                @click="clearSession"
              />
            </div>
          </template>

          <div class="text-sm text-gray-500">
            <p>Messages: {{ messages.length }}</p>
            <p>Session ID: {{ sessionId.slice(0, 8) }}...</p>
          </div>
        </UCard>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { v4 as uuidv4 } from 'uuid';

// Fetch datasets
const { data: datasets } = await useFetch('/api/datasets');

// State
const sessionId = ref(uuidv4());
const messages = ref<any[]>([]);
const inputMessage = ref('');
const thinking = ref(false);
const messagesContainer = ref<HTMLElement>();

const contextDatasetId = ref<number | null>(null);
const contextTarget = ref('');
const contextTimestamp = ref('');

// Computed
const datasetOptions = computed(() => {
  return (datasets.value || []).map((d: any) => ({
    label: d.name,
    value: d.id,
  }));
});

const selectedDataset = computed(() => {
  return (datasets.value || []).find((d: any) => d.id === contextDatasetId.value);
});

const columnOptions = computed(() => {
  if (!selectedDataset.value) return [];
  return JSON.parse(selectedDataset.value.columnNames);
});

const quickPrompts = [
  'Analyze my dataset',
  'What should I improve?',
  'Train a model',
  'Show statistics',
];

// Methods
async function sendMessage() {
  if (!inputMessage.value.trim()) return;

  const userMessage = {
    id: uuidv4(),
    role: 'user',
    content: inputMessage.value,
    createdAt: new Date().toISOString(),
  };

  messages.value.push(userMessage);
  const messageText = inputMessage.value;
  inputMessage.value = '';
  thinking.value = true;

  scrollToBottom();

  try {
    const response = await $fetch('/api/chat', {
      method: 'POST',
      body: {
        sessionId: sessionId.value,
        message: messageText,
        context: {
          datasetId: contextDatasetId.value,
          targetColumn: contextTarget.value,
          timestampColumn: contextTimestamp.value,
        },
      },
    });

    const assistantMessage = {
      id: uuidv4(),
      role: 'assistant',
      content: response.message,
      actions: response.actions,
      createdAt: new Date().toISOString(),
    };

    messages.value.push(assistantMessage);
  } catch (error) {
    console.error('Chat error:', error);
    messages.value.push({
      id: uuidv4(),
      role: 'assistant',
      content: 'Sorry, I encountered an error. Please try again.',
      createdAt: new Date().toISOString(),
    });
  } finally {
    thinking.value = false;
    scrollToBottom();
  }
}

function scrollToBottom() {
  nextTick(() => {
    if (messagesContainer.value) {
      messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight;
    }
  });
}

function formatTime(date: string) {
  return new Date(date).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

function clearSession() {
  messages.value = [];
  sessionId.value = uuidv4();
}

async function executeAction(action: any) {
  if (action.type === 'navigate') {
    navigateTo(action.href);
  } else if (action.type === 'train') {
    navigateTo(`/training?dataset=${contextDatasetId.value}`);
  }
}
</script>
