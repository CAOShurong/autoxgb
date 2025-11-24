# AutoXGBoost Studio UI

A custom web-based UI for AutoXGBoost built with Nuxt 3, Tailwind CSS, and SQLite.

## Architecture

```
studio-ui/
├── frontend/          # Nuxt 3 application
│   ├── pages/         # Route pages (Dashboard, Datasets, Training, etc.)
│   ├── layouts/       # App layouts
│   ├── components/    # Vue components
│   ├── server/        # Nuxt server API & database
│   │   ├── api/       # API endpoints
│   │   └── database/  # SQLite with Drizzle ORM
│   └── stores/        # Pinia state management
│
# Backend is now part of main autoxgb package
# Start with: autoxgb serve --port 8000
```

## Tech Stack

- **Frontend:** Nuxt 3, Vue 3, Tailwind CSS, Nuxt UI
- **Database:** SQLite with Drizzle ORM (easy to swap to PostgreSQL)
- **State:** Pinia for frontend state management
- **ML Backend:** FastAPI (Python)
- **Charts:** Chart.js

## Features

### Pages
- **Dashboard** - Overview, stats, quick actions
- **Datasets** - Upload, preview, manage datasets
- **Training** - Configure and run ML training
- **Experiments** - Track and compare experiments
- **Models** - Manage trained models
- **Chat** - Conversational AI interface

### Database Schema
- `datasets` - Uploaded data metadata
- `experiments` - Training runs with metrics
- `models` - Saved model artifacts
- `suggestions` - Analysis results
- `chat_history` - Conversation logs
- `predictions` - Stored predictions

## Getting Started

### Prerequisites
- Node.js 18+
- Python 3.9+
- Poetry (for main autoxgb)

### Installation

```bash
cd studio-ui/frontend

# Install dependencies
npm install

# Initialize database
npm run db:init

# Start development server
npm run dev
```

### Start ML Backend

```bash
# Install API dependencies
uv sync --extra api

# Start the API server
uv run autoxgb serve --port 8000

# With auto-reload for development
uv run autoxgb serve --port 8000 --reload
```

### Access the Application

- **Frontend:** http://localhost:3000
- **ML API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs

## Environment Variables

### Frontend (.env)
```env
ML_API_URL=http://localhost:8000
STUDIO_DB_PATH=./data/studio.db
```

### Backend
```env
DATA_DIR=./data
```

## API Endpoints

### Nuxt Server API (SQLite operations)
- `GET /api/dashboard` - Dashboard stats
- `GET/POST /api/datasets` - List/upload datasets
- `GET/POST /api/experiments` - List/create experiments
- `GET /api/models` - List models
- `POST /api/chat` - Chat messages

### FastAPI (ML operations)
- `POST /train` - Start training
- `GET /train/{id}/status` - Training status
- `POST /predict` - Make predictions
- `POST /analyze` - Analyze dataset
- `POST /chat` - Conversational AI
- `POST /explain` - SHAP explanations

## Database Abstraction

The database layer uses the Repository pattern with Drizzle ORM, making it easy to swap from SQLite to PostgreSQL or MySQL:

```typescript
// Example: Switch to PostgreSQL
import { drizzle } from 'drizzle-orm/node-postgres';
import { Pool } from 'pg';

const pool = new Pool({ connectionString: process.env.DATABASE_URL });
export const db = drizzle(pool, { schema });
```

## Development

### Type Checking
```bash
npm run typecheck
```

### Linting
```bash
npm run lint
```

### Build for Production
```bash
npm run build
npm run preview
```

## Benefits Over Streamlit

1. **Better Performance** - Nuxt SSR + client-side hydration
2. **Professional UI** - Tailwind + Nuxt UI components
3. **Type Safety** - Full TypeScript support
4. **Scalability** - Can deploy as static or server-rendered
5. **Database** - Persistent SQLite (upgradeable to PostgreSQL)
6. **Separation of Concerns** - Frontend and ML backend separate
7. **State Management** - Pinia for complex state
8. **SEO Ready** - Server-side rendering

## License

MIT License - see main project LICENSE.
