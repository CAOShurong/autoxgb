# AutoXGBoost Architecture

AutoXGBoost weaves together a high-accuracy XGBoost engine, an orchestration LLM, and an operational backbone that keeps models explainable and production-ready. This document captures the target architecture for the full platform and highlights the responsibilities of each layer.

## High-Level Layout
```
User Interfaces ──> LLM Orchestrator ──> Data Integration ──> AutoXGBoost Engine ──> MLOps & Storage
```

### User Interfaces
- Web dashboard for experiment management, reporting, and conversational control.
- CLI and notebook integrations for practitioners who prefer code-first workflows.
- API clients that submit training jobs, retrieve artifacts, and trigger retraining.

#### Single-Command CLI Contract
- Canonical entry: `autoxgb train <data-source>` executes ingestion, preprocessing, training, evaluation, and reporting in one step.
- Key flags: `--target`, `--task`, `--time-column`, `--id-column`, `--metric`, `--report`.
- Default behavior: auto-detects task type, applies time-aware validation when a time column is supplied, outputs model + metrics + SHAP artifacts + narrative report within a run directory.
- Extensibility: additional options map to orchestrator functions (custom feature recipes, registry destinations) as capabilities expand.
- Reference: see `docs/cli-reference.md` for detailed flag semantics, configuration precedence, and examples.

### LLM Orchestrator
- Interprets natural language requests, classifies tasks, and maps them to engine functions.
- Generates human-readable summaries and reports from model metrics and SHAP values.
- Maintains guardrails for safe prompt execution and captures telemetry for auditing.

### AutoXGBoost Engine
- Handles data ingestion, schema inference, and preprocessing (imputation, encoding, scaling).
- Runs automated hyperparameter optimization (Optuna-based search with LLM-informed priors).
- Produces evaluation metrics, cross-validation artifacts, and SHAP explainability outputs.
- Supports batch inference for tabular problems and baseline time-series workflows (time-aware splits, lag/rolling features), with streaming endpoints planned in later phases.

### Data Integration & Governance Layer
- Connectors for batch files, data warehouses (Snowflake, BigQuery, Redshift, Databricks), and SaaS systems capture datasets securely.
- Schema inference, data contracts, and quality gates validate incoming data before it reaches the engine.
- Metadata, lineage, and access controls synchronize with enterprise catalogs to meet governance standards.
- Future streaming adapters (Kafka/Redis) feed low-latency feature stores and inference services.
- Refer to `docs/data-governance.md` for detailed sourcing, quality, and governance workflows.

### MLOps & Storage Layer
- MLflow or equivalent registry for models, datasets, and experiment metadata.
- Drift detection services monitoring feature distributions and performance decay.
- Workflow scheduler (Celery/Dramatiq) that manages retraining, backfills, and reporting jobs.
- Persistent storage (PostgreSQL, object storage) for artifacts, reports, and user data.
- Compliance artifacts (model cards, bias reports, audit logs) captured alongside model versions for governance workflows.

## Data & Control Flow
1. Users issue single-command requests via the dashboard, CLI, or API.
2. Data integration layer fetches or receives datasets, validates schemas, and enforces quality gates.
3. The LLM Orchestrator parses intent, enriches requests with defaults, and calls engine APIs.
4. The engine orchestrates data prep, model training, evaluation, and SHAP analysis.
5. Outputs and metrics flow back to the LLM for narrative generation and to the dashboard for visualization.
6. Compliance artifacts (model cards, bias reports, audit logs) are generated and stored alongside run metadata.
7. Models, metrics, and lineage metadata are versioned in the registry.
8. Drift monitors consume production telemetry and schedule retraining via background workers.

## LLM Integration Points
- Prompt-driven pipeline creation (“train a churn model targeting churn_flag”).
- Narrative summaries for dashboards and compliance documentation.
- Root-cause analysis notifications when drift or performance drops are detected.
- Conversational assistants that accept follow-up instructions (e.g., adjust metrics, engineer features).

## Security & Compliance Considerations
- Authentication and authorization across UI, API, and LLM endpoints.
- Prompt sanitization and output validation to avoid unintended job execution.
- Audit logging for all model lifecycle events and LLM-generated recommendations.
- Configurable data retention policies aligned with industry regulations.

## Scalability Notes
- Stateless orchestrator and API pods behind a load balancer.
- Task queues isolate training workloads from synchronous API traffic.
- Configurable workers tuned for CPU/GPU requirements of XGBoost and SHAP.

## Future Enhancements
- Fine-tuned LLM specializing in tabular ML reasoning and AutoML task planning.
- Pluggable feature engineering library supporting vertical-specific transformations.
- Visual pipeline editor synchronizing with the underlying orchestration graph.
- Policy-driven evaluation suites for bias detection and fairness reporting.
- Streaming inference connectors (Kafka/Redis) and low-latency scoring services for advanced temporal workloads.
