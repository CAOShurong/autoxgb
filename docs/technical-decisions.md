# Technical Decisions & Stack

AutoXGBoost's architecture evolves across stages, balancing rapid iteration with production stability. This document maps implementation choices to roadmap phases and explains the rationale behind key technology selections.

## Stage 1 — Core Engine

**Objective:** Establish a robust Python package for automated XGBoost training with minimal dependencies.

### Technology Stack

| Component | Choice | Rationale |
| --------- | ------ | --------- |
| **Language** | Python 3.9+ | Dominant ML ecosystem, broad library support, team expertise. |
| **Data handling** | pandas, polars (optional) | pandas for compatibility; polars considered for performance on large datasets. |
| **ML framework** | XGBoost 2.x | Best-in-class gradient boosting for tabular data, active maintenance, GPU support. |
| **Hyperparameter tuning** | Optuna | Efficient sampling strategies, pruning, distributed optimization, strong community. |
| **Preprocessing** | scikit-learn | Industry-standard transformers, easy serialization, interoperability with XGBoost. |
| **Explainability** | SHAP | Model-agnostic explanations, strong theoretical foundation, visualization utilities. |
| **CLI framework** | Typer | Type-safe argument parsing, automatic help generation, minimal boilerplate. |
| **Package management** | Poetry | Dependency locking, reproducible environments, modern packaging workflows. |
| **Configuration** | YAML (pyyaml), TOML (optional) | Human-readable, hierarchical, widely adopted for ML pipelines. |
| **Testing** | pytest | Comprehensive fixture system, plugin ecosystem, industry standard. |

### Key Design Decisions

- **Single-algorithm focus:** Specializing in XGBoost rather than offering multi-algorithm ensembles keeps the API surface small and optimization deep.
- **Modular preprocessing:** Separate pipelines for imputation, encoding, and scaling allow users to override individual steps without reimplementing the entire workflow.
- **LLM integration (minimal):** Stage 1 uses OpenAI API or local Ollama for SHAP summary generation; more sophisticated orchestration deferred to Stage 2+.

### Deferred Choices

- **GPU acceleration:** Supported by XGBoost but not enforced; users opt in via configuration.
- **Distributed training:** Planned for Stage 3+ when datasets exceed single-node capacity.

## Stage 2 — Explainable Experience

**Objective:** Deliver interactive dashboards and LLM-authored narratives accessible to non-technical stakeholders.

### Technology Stack

| Component | Choice | Rationale |
| --------- | ------ | --------- |
| **Dashboard framework** | Streamlit or Gradio | Rapid prototyping, Python-native, low frontend complexity. |
| **Visualization** | Matplotlib, Plotly | Static exports (Matplotlib) and interactive charts (Plotly) for diverse reporting needs. |
| **LLM backend** | OpenAI API, Anthropic Claude API, Ollama (local) | Flexibility across hosted and on-premises deployments; Ollama for air-gapped environments. |
| **Report templating** | Jinja2 | Generate Markdown/HTML reports with dynamic content injection. |
| **Notebook support** | Jupyter integration | Allow inline visualizations and iterative exploration within notebooks. |

### Key Design Decisions

- **Dashboard choice:** Streamlit prioritized for community familiarity and ease of deployment; Gradio considered if HuggingFace integration becomes strategic.
- **LLM abstraction layer:** Unified interface over multiple providers prevents vendor lock-in and supports customer-specific model preferences.
- **Narrative templates:** Predefined structures for model cards, bias reports, and executive summaries ensure consistency across runs.

## Stage 3 — Continuous Operations

**Objective:** Add lifecycle management with drift detection, retraining automation, and stakeholder notifications.

### Technology Stack

| Component | Choice | Rationale |
| --------- | ------ | --------- |
| **Backend framework** | Flask or FastAPI | FastAPI preferred for async support, type validation, automatic OpenAPI docs. |
| **Database** | PostgreSQL | Mature, ACID-compliant, JSON support for metadata, strong ecosystem. |
| **Model registry** | MLflow | De facto standard, experiment tracking, artifact storage, model serving integration. |
| **Task queue** | Celery or Dramatiq | Celery for broad adoption; Dramatiq for simpler operational model (RabbitMQ/Redis). |
| **Drift detection** | Evidently AI (OSS) | Apache 2.0 licensed; includes all core drift detection, reports, and monitoring dashboard. |
| **Real-time updates** | Pushpin or WebSockets (via FastAPI) | Pushpin for horizontal scaling; native WebSockets acceptable for early SaaS. |
| **Notifications** | SMTP (email), Slack SDK, Microsoft Teams webhooks | Multi-channel alerts ensure stakeholders receive timely updates. |

### Key Design Decisions

- **Queue vs. scheduler:** Task queue handles retraining jobs; separate cron/scheduler manages cadence (daily, weekly drift checks).
- **Registry integration:** MLflow stores models, datasets, and lineage; separate metadata DB tracks user accounts and permissions.
- **Drift monitoring:** Evidently OSS provides all needed functionality (data quality, drift detection, performance monitoring); commercial Cloud/Enterprise tiers optional for managed hosting and collaboration features.
- **Drift thresholds:** Configurable per project with LLM-generated summaries when thresholds are breached.

## Stage 4 — Domain Templates

**Objective:** Deliver vertical-specific configurations and feature engineering accelerators.

### Technology Stack

| Component | Choice | Rationale |
| --------- | ------ | --------- |
| **Plugin system** | Python entrypoints (setuptools) | Standard mechanism for discoverable extensions without tight coupling. |
| **Feature engineering** | feature-engine, custom recipes | feature-engine for common transformations; domain logic in modular recipe classes. |
| **Domain libraries** | statsmodels (finance), prophet (time-series) | Leverage specialized tools for seasonality, trend decomposition, hierarchical models. |

### Key Design Decisions

- **Template packaging:** Each vertical ships as an optional install (e.g., `pip install autoxgb[finance]`) to avoid bloating core dependencies.
- **Configuration overrides:** Domain templates provide sensible defaults; users can override metrics, feature sets, or hyperparameter priors.
- **LLM fine-tuning (experimental):** Explore fine-tuning smaller LLMs on industry-specific terminology for finance, healthcare, etc.

## Stage 5 — Hosted Platform

**Objective:** Launch multi-tenant SaaS with API, dashboard, billing, and governance controls.

### Technology Stack

| Component | Choice | Rationale |
| --------- | ------ | --------- |
| **Frontend framework** | SvelteKit or React (Next.js) | SvelteKit for performance and DX; React/Next.js if team has existing expertise. |
| **UI library** | Tailwind CSS, Skeleton UI (Svelte), shadcn/ui (React) | Utility-first styling, accessible components, rapid prototyping. |
| **Authentication** | Auth0, Clerk, or custom OAuth2 | Managed identity for faster launch; custom OAuth2 for enterprise self-hosting. |
| **Billing** | Stripe | Industry standard, strong API, supports subscription and usage-based models. |
| **API gateway** | Kong or native FastAPI routing | Kong for rate limiting, analytics; native routing acceptable for early stage. |
| **Deployment** | Docker, Kubernetes | Containers for consistency; K8s for auto-scaling and multi-region deployments. |
| **Hosting** | Fly.io, Render, AWS ECS/EKS | Fly.io/Render for rapid iteration; AWS for enterprise tiers and compliance needs. |

### Key Design Decisions

- **Multi-tenancy model:** Schema-per-tenant in PostgreSQL for data isolation; shared infrastructure for compute and model registry.
- **Billing tiers:** Free (hobby), Professional (drift + advanced reports), Enterprise (SSO, private deployment, SLA).
- **API versioning:** Semantic versioning with deprecation warnings to support client upgrades gracefully.

## Stage 6 — Advanced Temporal & Streaming

**Objective:** Handle sophisticated time-series workloads and low-latency inference.

### Technology Stack

| Component | Choice | Rationale |
| --------- | ------ | --------- |
| **Time-series features** | tsfresh, feature-engine, custom | tsfresh for exhaustive feature extraction; custom recipes for domain-specific patterns. |
| **Streaming ingestion** | Kafka, Redis Streams | Kafka for high-throughput event logs; Redis Streams for simpler use cases. |
| **Feature store** | Feast, Tecton (managed) | Feast for open-source flexibility; Tecton if customers demand managed service. |
| **Backtesting** | Custom framework (walk-forward validation) | Existing libraries lack flexibility for rolling-window business logic. |
| **Forecasting extensions** | Prophet, Darts | Prophet for interpretable seasonality; Darts for neural forecasting experiments. |

### Key Design Decisions

- **Streaming vs. batch:** Separate pipelines; streaming feeds low-latency inference, batch retrains models overnight or weekly.
- **Feature lag enforcement:** Strict checks prevent using future data in lag/rolling features.
- **Probabilistic outputs:** Quantile regression in XGBoost for uncertainty estimates; defer full Bayesian approaches to later research.

## Stage 7 — Human-in-the-Loop Studio

**Objective:** Build a visual pipeline editor with conversational controls for real-time collaboration.

### Technology Stack

| Component | Choice | Rationale |
| --------- | ------ | --------- |
| **Frontend** | React Flow or SvelteFlow | Node-based pipeline editors with drag-and-drop, extensible node types. |
| **Real-time sync** | WebSockets (Socket.io or native) | Synchronize pipeline state across users editing the same workflow. |
| **LLM function calling** | OpenAI Function Calling, Anthropic Tool Use | Map natural language to structured API calls (add feature, adjust metric). |
| **Version control** | Git-backed pipeline serialization | Store pipeline definitions as JSON/YAML in Git for reproducibility and rollback. |

### Key Design Decisions

- **Visual + code duality:** Visual editor generates YAML/Python code; users can edit either representation and sync bidirectionally.
- **LLM instruction parsing:** Treat chat inputs as intents that map to pipeline mutations; maintain guardrails to prevent destructive operations.
- **Collaboration model:** Real-time for small teams; async workflows with approval queues for enterprise governance.

## Cross-Cutting Concerns

### Security
- **Secrets management:** Vault, AWS Secrets Manager, or GCP Secret Manager for API keys and credentials.
- **Encryption:** TLS in transit, AES-256 at rest for datasets and models.
- **Access control:** RBAC with attribute-based extensions for fine-grained permissions.

### Observability
- **Logging:** Structured logs (JSON) via Python `logging`, centralized in ELK or Datadog.
- **Metrics:** Prometheus + Grafana for system health; custom dashboards for model performance.
- **Tracing:** OpenTelemetry for distributed request tracing across LLM, engine, and storage layers.

### CI/CD
- **Testing:** pytest (unit), integration harness (CLI smoke tests), end-to-end (Playwright for dashboard).
- **Automation:** GitHub Actions or GitLab CI for linting, testing, Docker builds, deployment.
- **Releases:** Semantic versioning, automated changelog generation, blue-green deployments for SaaS.

## Migration & Compatibility

- **Backward compatibility:** CLI flag deprecation warnings, model version migrations scripted in Alembic-style tooling.
- **Data export:** Users can export trained models (pickle, ONNX) and datasets (CSV, Parquet) to avoid lock-in.
- **API stability:** Major versions introduce breaking changes with 6-month deprecation windows.

## Technology Selection Principles

1. **Proven over novel:** Favor mature, widely adopted tools unless a clear performance or capability gap exists.
2. **Modularity:** Each component should be swappable (e.g., Celery ↔ Dramatiq) without rewriting core logic.
3. **Cloud-agnostic:** Avoid vendor-specific services in the core engine; offer integrations as optional plugins.
4. **Community alignment:** Prefer technologies with active communities, strong documentation, and healthy contributor bases.
5. **Cost efficiency:** Balance managed services (faster iteration) with self-hosted options (lower operational cost at scale).

## Decision Log

Major technology changes will be documented in this section with rationale, date, and impact assessment.

| Date | Decision | Rationale |
| ---- | -------- | --------- |
| TBD | Selected FastAPI over Flask for Stage 3 | Async support, better OpenAPI integration, type safety. |
| TBD | Chose Optuna over Hyperopt | More active development, better pruning strategies, cleaner API. |

This log will evolve as the platform matures and new requirements emerge.
