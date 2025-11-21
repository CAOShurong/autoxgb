import { drizzle } from 'drizzle-orm/better-sqlite3';
import Database from 'better-sqlite3';
import * as schema from './schema';
import { eq, desc, and, sql } from 'drizzle-orm';

// Database path - configurable via environment
const DB_PATH = process.env.STUDIO_DB_PATH || './data/studio.db';

// Initialize SQLite database
const sqlite = new Database(DB_PATH);
sqlite.pragma('journal_mode = WAL'); // Better concurrent access

// Create Drizzle ORM instance
export const db = drizzle(sqlite, { schema });

// Re-export schema
export * from './schema';

// Database abstraction layer - Repository pattern for easy swapping
export const datasetRepository = {
  async findAll() {
    return db.select().from(schema.datasets).orderBy(desc(schema.datasets.uploadedAt));
  },

  async findById(id: number) {
    const result = await db.select().from(schema.datasets).where(eq(schema.datasets.id, id));
    return result[0] || null;
  },

  async create(data: schema.NewDataset) {
    const result = await db.insert(schema.datasets).values(data).returning();
    return result[0];
  },

  async delete(id: number) {
    await db.delete(schema.datasets).where(eq(schema.datasets.id, id));
  },

  async updateDescription(id: number, description: string) {
    await db.update(schema.datasets)
      .set({ description })
      .where(eq(schema.datasets.id, id));
  },
};

export const experimentRepository = {
  async findAll() {
    return db.select().from(schema.experiments).orderBy(desc(schema.experiments.createdAt));
  },

  async findById(id: number) {
    const result = await db.select().from(schema.experiments).where(eq(schema.experiments.id, id));
    return result[0] || null;
  },

  async findByDatasetId(datasetId: number) {
    return db.select().from(schema.experiments)
      .where(eq(schema.experiments.datasetId, datasetId))
      .orderBy(desc(schema.experiments.createdAt));
  },

  async create(data: schema.NewExperiment) {
    const result = await db.insert(schema.experiments).values(data).returning();
    return result[0];
  },

  async updateStatus(id: number, status: string, metrics?: string, completedAt?: string, duration?: number) {
    await db.update(schema.experiments)
      .set({
        status,
        metrics,
        completedAt,
        duration,
      })
      .where(eq(schema.experiments.id, id));
  },

  async updateResults(id: number, data: Partial<schema.NewExperiment>) {
    await db.update(schema.experiments)
      .set(data)
      .where(eq(schema.experiments.id, id));
  },

  async delete(id: number) {
    await db.delete(schema.experiments).where(eq(schema.experiments.id, id));
  },

  async getStats() {
    const total = await db.select({ count: sql<number>`count(*)` }).from(schema.experiments);
    const completed = await db.select({ count: sql<number>`count(*)` }).from(schema.experiments)
      .where(eq(schema.experiments.status, 'completed'));
    const byTask = await db.select({
      task: schema.experiments.task,
      count: sql<number>`count(*)`
    }).from(schema.experiments).groupBy(schema.experiments.task);

    return {
      total: total[0]?.count || 0,
      completed: completed[0]?.count || 0,
      byTask,
    };
  },
};

export const modelRepository = {
  async findAll() {
    return db.select().from(schema.models).orderBy(desc(schema.models.createdAt));
  },

  async findById(id: number) {
    const result = await db.select().from(schema.models).where(eq(schema.models.id, id));
    return result[0] || null;
  },

  async findByExperimentId(experimentId: number) {
    return db.select().from(schema.models)
      .where(eq(schema.models.experimentId, experimentId))
      .orderBy(desc(schema.models.createdAt));
  },

  async create(data: schema.NewModel) {
    const result = await db.insert(schema.models).values(data).returning();
    return result[0];
  },

  async setActive(id: number, isActive: boolean) {
    await db.update(schema.models)
      .set({ isActive })
      .where(eq(schema.models.id, id));
  },

  async delete(id: number) {
    await db.delete(schema.models).where(eq(schema.models.id, id));
  },
};

export const suggestionRepository = {
  async findByDatasetId(datasetId: number) {
    return db.select().from(schema.suggestions)
      .where(eq(schema.suggestions.datasetId, datasetId))
      .orderBy(schema.suggestions.priority);
  },

  async createMany(suggestions: schema.NewSuggestion[]) {
    if (suggestions.length === 0) return [];
    const result = await db.insert(schema.suggestions).values(suggestions).returning();
    return result;
  },

  async deleteByDatasetId(datasetId: number) {
    await db.delete(schema.suggestions).where(eq(schema.suggestions.datasetId, datasetId));
  },
};

export const chatRepository = {
  async findBySessionId(sessionId: string) {
    return db.select().from(schema.chatHistory)
      .where(eq(schema.chatHistory.sessionId, sessionId))
      .orderBy(schema.chatHistory.createdAt);
  },

  async create(data: schema.NewChatMessage) {
    const result = await db.insert(schema.chatHistory).values(data).returning();
    return result[0];
  },

  async deleteSession(sessionId: string) {
    await db.delete(schema.chatHistory).where(eq(schema.chatHistory.sessionId, sessionId));
  },

  async getRecentSessions(limit: number = 10) {
    return db.selectDistinct({ sessionId: schema.chatHistory.sessionId })
      .from(schema.chatHistory)
      .orderBy(desc(schema.chatHistory.createdAt))
      .limit(limit);
  },
};

export const predictionRepository = {
  async findByModelId(modelId: number) {
    return db.select().from(schema.predictions)
      .where(eq(schema.predictions.modelId, modelId))
      .orderBy(desc(schema.predictions.createdAt));
  },

  async create(data: schema.NewPrediction) {
    const result = await db.insert(schema.predictions).values(data).returning();
    return result[0];
  },

  async deleteByModelId(modelId: number) {
    await db.delete(schema.predictions).where(eq(schema.predictions.modelId, modelId));
  },
};

// Initialize database tables (run migrations)
export async function initializeDatabase() {
  // Create tables if they don't exist
  sqlite.exec(`
    CREATE TABLE IF NOT EXISTS datasets (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      name TEXT NOT NULL,
      filename TEXT NOT NULL,
      filepath TEXT NOT NULL,
      rows INTEGER NOT NULL,
      columns INTEGER NOT NULL,
      column_names TEXT NOT NULL,
      column_types TEXT NOT NULL,
      file_size INTEGER NOT NULL,
      uploaded_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL,
      description TEXT
    );

    CREATE TABLE IF NOT EXISTS experiments (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      name TEXT NOT NULL,
      dataset_id INTEGER REFERENCES datasets(id),
      task TEXT NOT NULL,
      target_column TEXT NOT NULL,
      timestamp_column TEXT,
      n_trials INTEGER DEFAULT 50,
      test_size REAL DEFAULT 0.2,
      horizon INTEGER,
      frequency TEXT,
      status TEXT DEFAULT 'pending',
      metrics TEXT,
      best_params TEXT,
      feature_importance TEXT,
      started_at TEXT,
      completed_at TEXT,
      duration INTEGER,
      created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL,
      notes TEXT
    );

    CREATE TABLE IF NOT EXISTS models (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      experiment_id INTEGER NOT NULL REFERENCES experiments(id),
      name TEXT NOT NULL,
      filepath TEXT NOT NULL,
      file_size INTEGER NOT NULL,
      version TEXT DEFAULT '1.0',
      created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL,
      is_active INTEGER DEFAULT 1
    );

    CREATE TABLE IF NOT EXISTS suggestions (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      dataset_id INTEGER NOT NULL REFERENCES datasets(id),
      category TEXT NOT NULL,
      priority TEXT NOT NULL,
      title TEXT NOT NULL,
      description TEXT NOT NULL,
      action TEXT,
      impact TEXT,
      created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL
    );

    CREATE TABLE IF NOT EXISTS chat_history (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      session_id TEXT NOT NULL,
      role TEXT NOT NULL,
      content TEXT NOT NULL,
      intent TEXT,
      metadata TEXT,
      created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL
    );

    CREATE TABLE IF NOT EXISTS predictions (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      model_id INTEGER NOT NULL REFERENCES models(id),
      input_data TEXT NOT NULL,
      output_data TEXT NOT NULL,
      confidence REAL,
      created_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL
    );

    CREATE INDEX IF NOT EXISTS idx_experiments_dataset ON experiments(dataset_id);
    CREATE INDEX IF NOT EXISTS idx_experiments_status ON experiments(status);
    CREATE INDEX IF NOT EXISTS idx_models_experiment ON models(experiment_id);
    CREATE INDEX IF NOT EXISTS idx_suggestions_dataset ON suggestions(dataset_id);
    CREATE INDEX IF NOT EXISTS idx_chat_session ON chat_history(session_id);
    CREATE INDEX IF NOT EXISTS idx_predictions_model ON predictions(model_id);
  `);
}
