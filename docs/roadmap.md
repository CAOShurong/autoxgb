# Product Roadmap

AutoXGBoost is planned as a staged rollout that starts with a focused Python engine and matures into a full SaaS platform with conversational intelligence. Each phase builds on the previous one to ensure stable foundations and fast feedback from early adopters.

## Stage 1 — Core Engine
- Deliverable: `autoxgb-core` Python package.
- Capabilities: automated preprocessing, governed data ingestion (batch loaders, warehouse connectors, schema validation), XGBoost training for classification/regression, baseline time-series support (time-aware splits and lag features), Optuna-based parameter search, SHAP analysis, CLI/notebook interface.
- Validation: regression, classification, and single-series forecasting smoke tests covering chronological splitting, leakage checks, and SHAP sanity comparisons.
- Goal: let developers train high-quality models with minimal configuration.

## Stage 2 — Explainable Experience
- Deliverable: reporting toolkit and interactive UI (Streamlit/Gradio).
- Capabilities: translate SHAP outputs into plain-language narratives, generate executive summaries, render feature importance dashboards, provide dataset diagnostics, auto-generate model cards and bias reports.
- Goal: make model insights accessible to technical and non-technical stakeholders while satisfying governance needs.

## Stage 3 — Continuous Operations
- Deliverable: MLOps layer for drift management and retraining automation.
- Capabilities: model registry integration, performance and drift monitoring, scheduled retraining, automated notifications (email/Slack) with LLM-authored status updates, governance workflow integration (approvals, audit logs).
- Goal: ensure deployed models remain accurate, auditable, and policy compliant over time.

## Stage 4 — Domain Templates
- Deliverable: vertical-specific presets (finance, retail, manufacturing, healthcare, logistics).
- Capabilities: domain-aware preprocessing, metric selection, feature engineering recipes, compliance-ready reports.
- Goal: reduce time-to-value for industries where tabular ML has clear patterns and regulations.

## Stage 5 — Hosted Platform
- Deliverable: multi-tenant SaaS offering with REST API and dashboard.
- Capabilities: dataset uploads, job orchestration, training status streams, billing, team workspaces, governance controls.
- Goal: provide a turnkey AutoML service that scales beyond code-first users.

## Stage 6 — Advanced Temporal & Streaming
- Deliverable: enhanced engine for sophisticated time-series modeling and online inference.
- Capabilities: advanced feature generation (seasonal decomposition, hierarchical forecasting), probabilistic forecasting options, backtesting suites, streaming endpoints via Kafka/Redis connectors, low-latency drift detection.
- Goal: address mission-critical forecasting, predictive maintenance, and other temporal workloads requiring real-time responsiveness.

## Stage 7 — Human-in-the-Loop Studio
- Deliverable: browser-based pipeline editor with LLM chat controls.
- Capabilities: visual data pipelines, interactive hyperparameter tweaking, quick rollback/version comparisons, conversational instructions to modify workflows.
- Goal: let analysts and business users collaborate with the system in real time.

## Milestone Cadence
- Stages 1–2: 3–6 months focused on developer adoption and explainability.
- Stages 3–5: 6–12 months layering operational reliability and monetization.
- Stages 6–7: expands sophistication based on user feedback and market traction.

Progress reviews occur at the end of each stage with success metrics covering model quality, usability, retention, and revenue targets where applicable.
