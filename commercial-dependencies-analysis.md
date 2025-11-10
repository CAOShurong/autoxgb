# Commercial Dependencies Analysis

This document identifies all commercial/proprietary subsystems referenced in the AutoXGBoost documentation and provides open-source alternatives for each.

## Executive Summary

**Current State:** The documentation includes **optional commercial integrations** but has **no hard commercial dependencies**. Every commercial service listed has viable open-source alternatives.

**Risk Level:** ✅ **Low** - The platform can be built entirely with open-source components.

---

## Commercial Components by Category

### 1. LLM Providers (Core Orchestration)

| Service | Type | Cost Model | Open-Source Alternative |
| ------- | ---- | ---------- | ----------------------- |
| **OpenAI API** | Commercial SaaS | Pay-per-token (~$0.002-0.03/1k tokens) | Ollama + llama3/mistral/phi (local inference) |
| **Anthropic Claude API** | Commercial SaaS | Pay-per-token (~$0.008-0.024/1k tokens) | Ollama + llama3/mistral/phi (local inference) |

**Dependency Level:** HIGH for LLM features, but mitigated by Ollama support

**Mitigation:**
- Documentation already specifies **Ollama** for air-gapped/on-premises deployments
- Can use local models: Llama 3, Mistral, Phi-3, Gemma
- Alternative hosted open-source: Hugging Face Inference API (free tier available)

**Recommendation:** ✅ Keep as-is (commercial optional, open-source default path exists)

---

### 2. Authentication & Identity (Stage 5+)

| Service | Type | Cost Model | Open-Source Alternative |
| ------- | ---- | ---------- | ----------------------- |
| **Auth0** | Commercial SaaS | Free tier (7k users), then $35-240/month | Keycloak, Authentik, Ory Kratos |
| **Clerk** | Commercial SaaS | Free tier (10k MAU), then $25-599/month | Keycloak, Supabase Auth, SuperTokens |

**Dependency Level:** MEDIUM for SaaS (Stage 5)

**Mitigation:**
- Documentation already mentions **"custom OAuth2"** for self-hosting
- Open-source options:
  - **Keycloak** (Red Hat-backed, mature, SAML/OAuth/OIDC)
  - **Authentik** (modern, Python-based, excellent UX)
  - **Ory Kratos** (cloud-native, headless)
  - **SuperTokens** (dev-friendly, self-hosted or managed)

**Recommendation:** ✅ Default to Keycloak for self-hosted; Auth0/Clerk optional for managed SaaS

---

### 3. Billing & Payments (Stage 5)

| Service | Type | Cost Model | Open-Source Alternative |
| ------- | ---- | ---------- | ----------------------- |
| **Stripe** | Commercial SaaS | 2.9% + $0.30 per transaction | Kill Bill, Lago, Invoice Ninja |

**Dependency Level:** MEDIUM for SaaS monetization (Stage 5 only)

**Mitigation:**
- **Kill Bill** (Netflix OSS, handles subscriptions, usage-based billing)
- **Lago** (modern, API-first, usage metering)
- **Paddle** (alternative commercial with simpler compliance)
- For open-source MVP: manual invoicing or basic PayPal integration

**Recommendation:** ⚠️ Stripe is industry-standard; hard to replace for production SaaS. Keep for managed service, skip for self-hosted.

---

### 4. Data Warehouse Connectors (Stage 1+)

| Service | Type | Cost Model | Open-Source Alternative |
| ------- | ---- | ---------- | ----------------------- |
| **Snowflake** | Commercial SaaS | Usage-based (~$2-4/credit) | PostgreSQL, DuckDB, ClickHouse |
| **BigQuery** | Commercial SaaS (GCP) | Query-based ($5-50/TB scanned) | PostgreSQL, ClickHouse, Apache Druid |
| **Redshift** | Commercial SaaS (AWS) | Hourly instance ($0.25-5/hour) | PostgreSQL, Greenplum, TimescaleDB |
| **Databricks** | Commercial SaaS | DBU-based ($0.07-2/DBU-hour) | Apache Spark, Trino, Presto |

**Dependency Level:** LOW (these are **connectors**, not dependencies)

**Mitigation:**
- Core platform works with **CSV, Parquet, PostgreSQL** (all open-source)
- Warehouse connectors are optional plugins for enterprise customers
- Open-source data warehouses:
  - **PostgreSQL** (OLTP/OLAP via extensions like pg_analytics)
  - **DuckDB** (embedded analytics, blazing fast)
  - **ClickHouse** (OLAP, columnar)
  - **Apache Druid** (real-time analytics)

**Recommendation:** ✅ Keep connectors as optional; default to PostgreSQL + DuckDB

---

### 5. SaaS Data Integrations (Optional)

| Service | Type | Cost Model | Open-Source Alternative |
| ------- | ---- | ---------- | ----------------------- |
| **Salesforce** | CRM SaaS | $25-300/user/month | ERPNext, SuiteCRM, Odoo |
| **HubSpot** | Marketing SaaS | Free-$3,200/month | Mautic, ERPNext |
| **Shopify** | E-commerce SaaS | $29-299/month | WooCommerce, Magento, Medusa |
| **ServiceNow** | ITSM SaaS | Enterprise pricing | iTop, GLPI, Zammad |

**Dependency Level:** NONE (optional connectors only)

**Mitigation:**
- These are purely **optional integrations** for customer convenience
- Not required for core functionality
- Open-source equivalents exist but are less common in target market

**Recommendation:** ✅ Keep as optional enterprise features; not critical path

---

### 6. Infrastructure & Hosting (Stage 3+)

| Service | Type | Cost Model | Open-Source Alternative |
| ------- | ---- | ---------- | ----------------------- |
| **Fly.io** | PaaS | Usage-based ($0.0000008/sec) | Self-hosted Docker/K8s |
| **Render** | PaaS | $7-85/month per service | Self-hosted Docker/K8s |
| **AWS ECS/EKS** | Cloud (AWS) | Instance + management fees | Self-hosted Kubernetes, Nomad |

**Dependency Level:** NONE (deployment targets, not code dependencies)

**Mitigation:**
- Full support for **self-hosted Docker** and **Kubernetes**
- Cloud platforms are deployment options, not requirements
- Open-source alternatives:
  - **Docker Compose** (simple deployments)
  - **Kubernetes** (K8s, k3s, microk8s)
  - **Nomad** (HashiCorp, simpler than K8s)

**Recommendation:** ✅ Support all deployment models; prioritize Docker Compose for self-hosted MVP

---

### 7. Secrets Management (Stage 3+)

| Service | Type | Cost Model | Open-Source Alternative |
| ------- | ---- | ---------- | ----------------------- |
| **Vault** | Open-Core (HashiCorp) | Free OSS, $0.03-0.05/hour for Cloud | Vault OSS, Infisical, Doppler OSS |
| **AWS Secrets Manager** | Commercial (AWS) | $0.40/secret/month + API calls | Vault OSS, Infisical |
| **GCP Secret Manager** | Commercial (GCP) | $0.06/10k accesses | Vault OSS, Infisical |

**Dependency Level:** MEDIUM for production deployments

**Mitigation:**
- **Vault OSS** is fully open-source (MPL 2.0 license)
- **Infisical** (MIT license, modern, dev-friendly)
- **Doppler** (has free tier + OSS SDK)
- Environment variables (simple, acceptable for Stage 1-2)

**Recommendation:** ✅ Default to Vault OSS; env vars for dev/staging

---

### 8. Drift Detection (Stage 3)

| Service | Type | Cost Model | Open-Source Alternative |
| ------- | ---- | ---------- | ----------------------- |
| **Evidently AI OSS** | Open Source (Apache 2.0) | Free | alibi-detect, NannyML, custom |
| **Evidently Cloud** | Commercial SaaS (optional) | Usage-based pricing | Use OSS version |
| **Evidently Enterprise** | Commercial Self-Hosted (optional) | Enterprise pricing | Use OSS version |

**Dependency Level:** LOW - OSS version is sufficient

**What's Included in OSS (Free):**
- All core drift detection and evaluation functionality
- Reports and test suites for data quality, drift, and model performance
- Monitoring dashboard (lightweight deployment)
- Custom metrics and checks (100+ built-in)
- API access for programmatic use
- JSON report storage

**What Requires Commercial License:**
- No-code evaluations and trace viewer
- Scheduled evaluations and workflow automation
- Dataset management and raw data storage
- Synthetic data generation
- Authentication and RBAC
- Managed hosting (Cloud) or dedicated support (Enterprise)

**Mitigation:**
- **Evidently OSS is fully functional** for AutoXGBoost's Stage 3 drift detection needs
- Commercial features are convenience/collaboration tools, not core functionality
- Alternatives if avoiding Evidently entirely:
  - **alibi-detect** (Seldon, Apache 2.0) - statistical drift detection
  - **NannyML** (Apache 2.0) - performance estimation and drift detection
  - **Custom implementation** using scipy/statsmodels for statistical tests

**Recommendation:** ✅ Use Evidently OSS (Apache 2.0); commercial tiers optional for enterprise UX

---

### 9. Observability & Monitoring (Stage 3+)

| Service | Type | Cost Model | Open-Source Alternative |
| ------- | ---- | ---------- | ----------------------- |
| **Datadog** | Commercial SaaS | $15-23/host/month | Grafana + Prometheus + Loki |
| **ELK Stack** | Open-Core (Elastic) | Free OSS, paid features | ELK OSS, Grafana Loki + Promtail |

**Dependency Level:** LOW (operational tooling)

**Mitigation:**
- **ELK Stack (Elasticsearch, Logstash, Kibana)** is open-source (Apache 2.0 for core)
- Full open-source alternative: **Grafana stack**
  - **Prometheus** (metrics)
  - **Loki** (logs)
  - **Tempo** (traces)
  - **Grafana** (dashboards)
- All fully open-source, production-ready

**Recommendation:** ✅ Default to Grafana stack; Datadog optional for managed service

---

### 9. API Gateway & Rate Limiting (Stage 5+)

| Service | Type | Cost Model | Open-Source Alternative |
| ------- | ---- | ---------- | ----------------------- |
| **Kong** | Open-Core | Free OSS, $0.01-0.03/hour for Enterprise | Kong OSS, Traefik, Tyk OSS |

**Dependency Level:** LOW (Stage 5+ optimization)

**Mitigation:**
- **Kong OSS** is Apache 2.0 licensed (fully open-source)
- **Traefik** (MIT/Apache, cloud-native, excellent K8s integration)
- **Tyk OSS** (MPL, lightweight)
- **FastAPI native** rate limiting (via slowapi library)

**Recommendation:** ✅ Use Kong OSS or Traefik; commercial Kong optional

---

### 10. Feature Store (Stage 6)

| Service | Type | Cost Model | Open-Source Alternative |
| ------- | ---- | ---------- | ----------------------- |
| **Tecton** | Commercial SaaS | Enterprise pricing | Feast (OSS), Feathr (OSS) |

**Dependency Level:** NONE (Stage 6 optional feature)

**Mitigation:**
- **Feast** (Tecton's open-source predecessor, Apache 2.0)
- **Feathr** (LinkedIn OSS, Azure-backed)
- **Butterfree** (QuintoAndar OSS)
- Can build custom with Redis + PostgreSQL

**Recommendation:** ✅ Default to Feast OSS; Tecton optional for enterprises

---

### 11. Notification Services

| Service | Type | Cost Model | Open-Source Alternative |
| ------- | ---- | ---------- | ----------------------- |
| **Slack** | Freemium SaaS | Free tier, $8-15/user/month for Pro | Mattermost, Rocket.Chat, Zulip |
| **Microsoft Teams** | Commercial (Microsoft 365) | $4-22/user/month | Mattermost, Element (Matrix) |

**Dependency Level:** NONE (notification targets, not dependencies)

**Mitigation:**
- These are **webhook destinations**, not core dependencies
- Support open protocols: **email (SMTP)**, **webhooks**
- Open-source chat: Mattermost, Rocket.Chat (Slack-compatible webhooks)

**Recommendation:** ✅ Support generic webhooks + email; Slack/Teams optional

---

### 12. Data Governance Catalogs (Optional)

| Service | Type | Cost Model | Open-Source Alternative |
| ------- | ---- | ---------- | ----------------------- |
| **Collibra** | Commercial SaaS | Enterprise pricing | Apache Atlas, Amundsen, DataHub |
| **Alation** | Commercial SaaS | Enterprise pricing | Apache Atlas, Amundsen, DataHub |

**Dependency Level:** NONE (optional integrations)

**Mitigation:**
- **Apache Atlas** (Hadoop ecosystem, mature)
- **Amundsen** (Lyft OSS, modern UX)
- **DataHub** (LinkedIn OSS, active development)
- **OpenMetadata** (Collate, comprehensive)

**Recommendation:** ✅ Build native lineage tracking; integrate with OSS catalogs

---

## Summary: Commercial vs Open-Source

### Required for Core Functionality: **0 Commercial Dependencies**

| Stage | Commercial Used? | Can Be Fully OSS? | Notes |
| ----- | --------------- | ----------------- | ----- |
| Stage 1 (Core Engine) | Optional (OpenAI/Anthropic) | ✅ Yes (Ollama) | All ML libs are OSS |
| Stage 2 (Explainability) | Optional (LLM APIs) | ✅ Yes (Ollama) | Dashboards fully OSS |
| Stage 3 (MLOps) | No | ✅ Yes | Evidently OSS sufficient |
| Stage 4 (Domain) | No | ✅ Yes | Feature libs all OSS |
| Stage 5 (SaaS) | Optional (Stripe for billing) | ⚠️ Yes (Kill Bill) | Stripe recommended but not required |
| Stage 6 (Streaming) | No | ✅ Yes | Feast OSS, Kafka OSS |
| Stage 7 (Studio) | Optional (LLM APIs) | ✅ Yes (Ollama) | All web stack OSS |

### Recommended Open-Source Stack

```yaml
# Fully OSS AutoXGBoost Stack

# Core ML
ml_framework: XGBoost (Apache 2.0)
preprocessing: scikit-learn (BSD)
tuning: Optuna (MIT)
explainability: SHAP (MIT)

# LLM (air-gapped capable)
llm_runtime: Ollama (MIT)
models: llama3, mistral, phi-3 (various open licenses)

# Backend
api: FastAPI (MIT)
database: PostgreSQL (PostgreSQL License)
queue: Dramatiq (LGPL) or Celery (BSD)
cache: Redis (BSD)

# MLOps
registry: MLflow (Apache 2.0)
drift: Evidently AI OSS (Apache 2.0)
lineage: Custom + OpenMetadata (Apache 2.0)

# Infrastructure
containers: Docker (Apache 2.0)
orchestration: Kubernetes (Apache 2.0) or Docker Compose
secrets: Vault OSS (MPL 2.0) or Infisical (MIT)

# Observability
metrics: Prometheus (Apache 2.0)
logs: Loki (AGPLv3)
traces: Tempo (AGPLv3)
dashboards: Grafana (AGPLv3)

# Auth (self-hosted)
identity: Keycloak (Apache 2.0) or Authentik (MIT)

# Data warehouse (optional)
warehouse: PostgreSQL + DuckDB (MIT)
lakehouse: Apache Iceberg (Apache 2.0) + MinIO (AGPLv3)

# Feature store (Stage 6)
features: Feast (Apache 2.0)

# Billing (Stage 5 - challenge)
billing: Kill Bill (Apache 2.0) or manual invoicing
```

---

## Risk Assessment

### No Risk (Already Open Source)
- ✅ Evidently AI → Using OSS version (Apache 2.0)
- ✅ MLflow → OSS (Apache 2.0)
- ✅ All ML libraries → XGBoost, scikit-learn, SHAP, Optuna (OSS)

### Low Risk (Easily Replaceable)
- ✅ LLM APIs → Ollama + local models
- ✅ Auth0/Clerk → Keycloak, Authentik
- ✅ Cloud hosting → Self-hosted K8s/Docker
- ✅ Datadog → Grafana stack
- ✅ Data warehouses → PostgreSQL/DuckDB
- ✅ Kong → Traefik or Kong OSS
- ✅ Tecton → Feast
- ✅ Evidently Cloud/Enterprise → Evidently OSS

### Medium Risk (Requires Integration Work)
- ⚠️ Stripe → Kill Bill (needs setup/integration effort)
- ⚠️ SaaS connectors → Custom ETL (if targeting Salesforce/HubSpot alternatives)

### High Risk (Hard to Avoid)
- 🔴 None identified

---

## Licensing Review

All open-source alternatives recommended use **permissive licenses**:

| License Type | Examples | Commercial Use | Modifications | Attribution |
| ------------ | -------- | -------------- | ------------- | ----------- |
| **Permissive** | MIT, Apache 2.0, BSD | ✅ Yes | ✅ Yes | Required |
| **Weak Copyleft** | MPL 2.0, LGPL | ✅ Yes | ✅ Yes (file-level) | Required |
| **Strong Copyleft** | AGPLv3 | ⚠️ SaaS requires source disclosure | ✅ Yes | Required + source |

**AGPLv3 Components:**
- Grafana, Loki, Tempo (observability)
- MinIO (object storage)

**Mitigation:** AGPLv3 is acceptable for infrastructure (not distributed to customers). For fully permissive stack, use ELK (Apache 2.0) or Prometheus + custom logging.

---

## Recommendations

### For Open-Source First Approach:

1. **Stage 1-2:** Zero commercial dependencies
   - Use Ollama + Llama3/Mistral for LLM features
   - All other components are MIT/Apache 2.0 licensed

2. **Stage 3-4:** Continue OSS-only
   - MLflow, Evidently OSS, PostgreSQL, Redis
   - Keycloak for auth (if needed)

3. **Stage 5 (SaaS Launch):**
   - **Challenge:** Billing/payments
   - **Options:**
     - Kill Bill (OSS, complex setup)
     - Manual invoicing initially
     - Partner with payment processor (Stripe reasonable for managed service)
   - **Auth:** Keycloak self-hosted or Auth0 free tier

4. **Stage 6-7:** OSS feasible
   - Feast for feature store
   - Continue Ollama or add commercial LLM tier for better quality

### For Commercial Hybrid (Recommended):

1. **Keep commercial LLM APIs optional** - let users choose OpenAI/Anthropic/Ollama
2. **Use Stripe for managed SaaS billing** - industry standard, worth the 2.9%
3. **Default to OSS everywhere else** - maximize flexibility and cost control
4. **Offer both deployment models:**
   - Self-hosted: 100% OSS (Ollama, Keycloak, no billing)
   - Managed SaaS: Commercial LLMs + Stripe for better UX

---

## Final Verdict

**AutoXGBoost can be built as a 100% open-source platform.** All commercial components listed in the documentation are:

1. **Optional integrations** (data warehouse connectors, SaaS tools)
2. **Deployment choices** (cloud platforms vs self-hosted)
3. **Convenience services** (managed LLMs vs local inference)
4. **Optional upgrades** (Evidently Cloud/Enterprise vs OSS)

### Key Clarifications

**Evidently AI:** The documentation references "Evidently AI" which is **fully open source (Apache 2.0)**. The OSS version includes all core drift detection, evaluation, and monitoring features needed for AutoXGBoost. Commercial offerings (Cloud/Enterprise) add convenience features like managed hosting, no-code workflows, and RBAC, but are **not required**.

**Alternative drift detection options:**
- **alibi-detect** (Apache 2.0) - Seldon's statistical drift detection
- **NannyML** (Apache 2.0) - performance monitoring without ground truth
- **Custom implementation** - scipy/statsmodels for KS tests, PSI, etc.

### Only "Challenging" Commercial Area

**Billing for SaaS** (Stage 5) - Stripe is the industry standard and offers the best developer experience. Open-source alternative (Kill Bill) requires significant setup but is viable for fully OSS deployments.

**For self-hosted deployments, billing isn't needed at all.**

---

**No vendor lock-in. No commercial blockers. Fully OSS-capable. ✅**
