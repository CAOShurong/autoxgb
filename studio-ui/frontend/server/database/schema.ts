import { sqliteTable, text, integer, real, blob } from 'drizzle-orm/sqlite-core';
import { sql } from 'drizzle-orm';

// Datasets table - stores uploaded data metadata
export const datasets = sqliteTable('datasets', {
  id: integer('id').primaryKey({ autoIncrement: true }),
  name: text('name').notNull(),
  filename: text('filename').notNull(),
  filepath: text('filepath').notNull(),
  rows: integer('rows').notNull(),
  columns: integer('columns').notNull(),
  columnNames: text('column_names').notNull(), // JSON array
  columnTypes: text('column_types').notNull(), // JSON object
  fileSize: integer('file_size').notNull(),
  uploadedAt: text('uploaded_at').default(sql`CURRENT_TIMESTAMP`).notNull(),
  description: text('description'),
});

// Experiments table - training runs with metrics
export const experiments = sqliteTable('experiments', {
  id: integer('id').primaryKey({ autoIncrement: true }),
  name: text('name').notNull(),
  datasetId: integer('dataset_id').references(() => datasets.id),
  task: text('task').notNull(), // 'classification', 'regression', 'forecasting'
  targetColumn: text('target_column').notNull(),
  timestampColumn: text('timestamp_column'),

  // Training parameters
  nTrials: integer('n_trials').default(50),
  testSize: real('test_size').default(0.2),
  horizon: integer('horizon'), // for forecasting
  frequency: text('frequency'), // for forecasting

  // Results
  status: text('status').default('pending'), // 'pending', 'running', 'completed', 'failed'
  metrics: text('metrics'), // JSON object with task-specific metrics
  bestParams: text('best_params'), // JSON object
  featureImportance: text('feature_importance'), // JSON array

  // Timing
  startedAt: text('started_at'),
  completedAt: text('completed_at'),
  duration: integer('duration'), // seconds

  // Metadata
  createdAt: text('created_at').default(sql`CURRENT_TIMESTAMP`).notNull(),
  notes: text('notes'),
});

// Models table - saved model artifacts
export const models = sqliteTable('models', {
  id: integer('id').primaryKey({ autoIncrement: true }),
  experimentId: integer('experiment_id').references(() => experiments.id).notNull(),
  name: text('name').notNull(),
  filepath: text('filepath').notNull(),
  fileSize: integer('file_size').notNull(),
  version: text('version').default('1.0'),
  createdAt: text('created_at').default(sql`CURRENT_TIMESTAMP`).notNull(),
  isActive: integer('is_active', { mode: 'boolean' }).default(true),
});

// Suggestions table - cached analysis results
export const suggestions = sqliteTable('suggestions', {
  id: integer('id').primaryKey({ autoIncrement: true }),
  datasetId: integer('dataset_id').references(() => datasets.id).notNull(),
  category: text('category').notNull(), // 'missing_features', 'data_quality', etc.
  priority: text('priority').notNull(), // 'CRITICAL', 'HIGH', 'MEDIUM', 'LOW'
  title: text('title').notNull(),
  description: text('description').notNull(),
  action: text('action'),
  impact: text('impact'),
  createdAt: text('created_at').default(sql`CURRENT_TIMESTAMP`).notNull(),
});

// Chat history table - conversation logs
export const chatHistory = sqliteTable('chat_history', {
  id: integer('id').primaryKey({ autoIncrement: true }),
  sessionId: text('session_id').notNull(),
  role: text('role').notNull(), // 'user', 'assistant'
  content: text('content').notNull(),
  intent: text('intent'), // detected intent for user messages
  metadata: text('metadata'), // JSON for additional data
  createdAt: text('created_at').default(sql`CURRENT_TIMESTAMP`).notNull(),
});

// Predictions table - stored predictions for analysis
export const predictions = sqliteTable('predictions', {
  id: integer('id').primaryKey({ autoIncrement: true }),
  modelId: integer('model_id').references(() => models.id).notNull(),
  inputData: text('input_data').notNull(), // JSON
  outputData: text('output_data').notNull(), // JSON
  confidence: real('confidence'),
  createdAt: text('created_at').default(sql`CURRENT_TIMESTAMP`).notNull(),
});

// Type exports for TypeScript
export type Dataset = typeof datasets.$inferSelect;
export type NewDataset = typeof datasets.$inferInsert;
export type Experiment = typeof experiments.$inferSelect;
export type NewExperiment = typeof experiments.$inferInsert;
export type Model = typeof models.$inferSelect;
export type NewModel = typeof models.$inferInsert;
export type Suggestion = typeof suggestions.$inferSelect;
export type NewSuggestion = typeof suggestions.$inferInsert;
export type ChatMessage = typeof chatHistory.$inferSelect;
export type NewChatMessage = typeof chatHistory.$inferInsert;
export type Prediction = typeof predictions.$inferSelect;
export type NewPrediction = typeof predictions.$inferInsert;
