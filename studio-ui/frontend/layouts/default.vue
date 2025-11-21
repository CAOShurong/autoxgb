<template>
  <div class="min-h-screen bg-gray-50 dark:bg-gray-900">
    <!-- Sidebar -->
    <aside class="fixed inset-y-0 left-0 z-50 w-64 bg-white dark:bg-gray-800 border-r border-gray-200 dark:border-gray-700">
      <div class="flex flex-col h-full">
        <!-- Logo -->
        <div class="flex items-center h-16 px-6 border-b border-gray-200 dark:border-gray-700">
          <h1 class="text-xl font-bold text-primary-600 dark:text-primary-400">
            AutoXGBoost Studio
          </h1>
        </div>

        <!-- Navigation -->
        <nav class="flex-1 px-4 py-4 space-y-1 overflow-y-auto">
          <NuxtLink
            v-for="item in navigation"
            :key="item.href"
            :to="item.href"
            class="flex items-center px-3 py-2 text-sm font-medium rounded-lg transition-colors"
            :class="[
              $route.path === item.href
                ? 'bg-primary-50 text-primary-700 dark:bg-primary-900 dark:text-primary-200'
                : 'text-gray-700 hover:bg-gray-100 dark:text-gray-300 dark:hover:bg-gray-700'
            ]"
          >
            <UIcon :name="item.icon" class="w-5 h-5 mr-3" />
            {{ item.name }}
          </NuxtLink>
        </nav>

        <!-- Footer -->
        <div class="p-4 border-t border-gray-200 dark:border-gray-700">
          <div class="flex items-center justify-between text-xs text-gray-500">
            <span>v{{ config.public.version }}</span>
            <UButton
              variant="ghost"
              size="xs"
              :icon="isDark ? 'i-heroicons-sun' : 'i-heroicons-moon'"
              @click="isDark = !isDark"
            />
          </div>
        </div>
      </div>
    </aside>

    <!-- Main content -->
    <main class="pl-64">
      <div class="p-6">
        <slot />
      </div>
    </main>
  </div>
</template>

<script setup lang="ts">
const config = useRuntimeConfig();
const colorMode = useColorMode();
const isDark = computed({
  get: () => colorMode.value === 'dark',
  set: (value) => {
    colorMode.preference = value ? 'dark' : 'light';
  },
});

const navigation = [
  { name: 'Dashboard', href: '/', icon: 'i-heroicons-home' },
  { name: 'Datasets', href: '/datasets', icon: 'i-heroicons-folder' },
  { name: 'Training', href: '/training', icon: 'i-heroicons-play-circle' },
  { name: 'Experiments', href: '/experiments', icon: 'i-heroicons-beaker' },
  { name: 'Models', href: '/models', icon: 'i-heroicons-cube' },
  { name: 'Chat', href: '/chat', icon: 'i-heroicons-chat-bubble-left-right' },
];
</script>
