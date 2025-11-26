# AutoXGBoost Dashboard

Modern Vue 3 + TypeScript + Tailwind CSS dashboard for AutoXGBoost Studio.

## Features

- ✅ Dashboard with stats and quick actions
- ✅ Dataset management
- ✅ Training interface
- ✅ Experiments tracking with comparison
- ✅ Model registry
- ✅ Conversational AI chat
- ✅ Dark mode support
- ✅ Responsive design
- ✅ Real-time updates
- ✅ Type-safe with TypeScript

## Tech Stack

- **Framework:** Vue 3 (Composition API)
- **Build Tool:** Vite
- **Language:** TypeScript
- **Styling:** Tailwind CSS
- **State:** Pinia
- **Routing:** Vue Router
- **Charts:** Chart.js
- **Icons:** Heroicons
- **HTTP Client:** Axios

## Project Structure

```
src/
├── components/       # Reusable components
│   ├── StatCard.vue
│   └── StatusBadge.vue
├── views/            # Page components
│   ├── Dashboard.vue
│   ├── Datasets.vue
│   ├── Training.vue
│   ├── Experiments.vue
│   ├── Models.vue
│   ├── Chat.vue
│   └── Settings.vue
├── stores/           # Pinia stores
│   ├── datasets.ts
│   ├── experiments.ts
│   └── ui.ts
├── services/         # API services
│   └── api.ts
├── types/            # TypeScript types
│   └── index.ts
├── router/           # Vue Router
│   └── index.ts
├── App.vue           # Root component
├── main.ts           # App entry
└── style.css         # Global styles
```

## Getting Started

### Prerequisites

- Node.js 18+
- AutoXGBoost API server running (`uv run autoxgb serve`)

### Installation

```bash
cd studio-ui/dashboard

# Install dependencies
npm install

# Start development server
npm run dev
```

The dashboard will be available at http://localhost:3000

### Build for Production

```bash
# Type check
npm run type-check

# Build
npm run build

# Preview production build
npm run preview
```

## Development

### API Configuration

The Vite dev server proxies `/api` requests to `http://localhost:8000` (the AutoXGBoost API server).

To change the API URL, edit `vite.config.ts`:

```typescript
server: {
  proxy: {
    '/api': {
      target: 'http://your-api-server:8000',
      changeOrigin: true,
    },
  },
}
```

### Adding New Pages

1. Create view component in `src/views/`
2. Add route in `src/router/index.ts`
3. Add navigation item in `src/App.vue`

### State Management

Use Pinia stores for global state:

```typescript
// In component
import { useDatasetsStore } from '@/stores/datasets'

const datasetsStore = useDatasetsStore()
await datasetsStore.fetchDatasets()
```

### Making API Calls

```typescript
import { getDatasets } from '@/services/api'

const response = await getDatasets()
const datasets = response.data
```

## Features Roadmap

### Phase 1: Foundation ✅
- [x] Project setup
- [x] Router configuration
- [x] Pinia stores
- [x] API service
- [x] Layout and navigation
- [x] Dashboard page

### Phase 2: Core Features (Next)
- [ ] Datasets management (upload, list, preview)
- [ ] Training interface (configuration, live progress)
- [ ] Experiments page (list, compare, charts)

### Phase 3: Advanced Features
- [ ] Real-time updates via WebSocket
- [ ] Chat interface
- [ ] Model explainability visualizations
- [ ] Settings page

### Phase 4: Polish
- [ ] Mobile optimization
- [ ] Animations and transitions
- [ ] Error boundaries
- [ ] Loading states
- [ ] Empty states

## Contributing

When adding new features:

1. Follow Vue 3 Composition API patterns
2. Use TypeScript for type safety
3. Follow Tailwind utility-first approach
4. Keep components small and focused
5. Use Pinia for state management
6. Handle loading and error states

## License

MIT License - see main project LICENSE
