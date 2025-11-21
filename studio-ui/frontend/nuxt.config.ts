// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  compatibilityDate: '2024-04-03',
  devtools: { enabled: true },

  modules: [
    '@nuxt/ui',
    '@pinia/nuxt',
  ],

  // Tailwind is included via @nuxt/ui
  ui: {
    icons: ['heroicons', 'lucide'],
  },

  // Runtime config
  runtimeConfig: {
    // Private keys (server-side only)
    mlApiUrl: process.env.ML_API_URL || 'http://localhost:8000',
    dbPath: process.env.STUDIO_DB_PATH || './data/studio.db',

    // Public keys (exposed to client)
    public: {
      appName: 'AutoXGBoost Studio',
      version: '1.0.0',
    },
  },

  // App configuration
  app: {
    head: {
      title: 'AutoXGBoost Studio',
      meta: [
        { name: 'description', content: 'Enterprise-grade ML platform with conversational AI' },
      ],
    },
  },

  // Nitro server configuration
  nitro: {
    // SQLite needs to be externalized
    externals: {
      inline: ['better-sqlite3'],
    },
  },

  // TypeScript strict mode
  typescript: {
    strict: true,
  },
});
