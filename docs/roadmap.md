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
- Capabilities: domain-aware preprocessing, metric selection, feature engineering recipes, compliance-ready reports, LLM-powered narratives for business-friendly insights.
- Goal: reduce time-to-value for industries where tabular ML has clear patterns and regulations.

## Stage 5 — Advanced Temporal
- Deliverable: enhanced engine for sophisticated time-series modeling and forecasting.
- Capabilities: automatic lag generation with ACF/PACF analysis, seasonal decomposition (STL), holiday calendars, cyclical encoding, multi-horizon forecasting with prediction intervals, walk-forward validation, specialized temporal metrics (MASE, SMAPE).
- Goal: address mission-critical forecasting, demand prediction, and temporal workloads with state-of-the-art time-series features.

## Stage 6 — Human-in-the-Loop Studio
- Deliverable: interactive pipeline editor with LLM-powered conversational controls (Jupyter/Streamlit extension).
- Capabilities: visual data pipeline builder, interactive hyperparameter tuning, conversational workflow modifications, quick experiment rollback/comparisons, guided feature engineering suggestions, collaborative annotations.
- Goal: let analysts and business users collaborate with the ML system through natural language and visual interfaces.

## Stage 7 — SaaS Platform
- Deliverable: multi-tenant SaaS offering with REST API and web dashboard.
- Capabilities: dataset uploads, job orchestration, training status streams, model deployment APIs, API key management, usage analytics, billing, team workspaces, governance controls, white-label options.
- Goal: provide a turnkey AutoML service that scales beyond code-first users and enables enterprise deployment.

## Milestone Cadence
- Stages 1–2: 3–6 months focused on developer adoption and explainability.
- Stages 3–5: 6–12 months layering operational reliability and advanced time-series capabilities.
- Stage 6: adds conversational intelligence and human-in-the-loop workflows.
- Stage 7: expands to full SaaS platform based on user feedback and market traction.

Progress reviews occur at the end of each stage with success metrics covering model quality, usability, retention, and revenue targets where applicable.
