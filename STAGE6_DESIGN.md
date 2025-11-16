# Stage 6: Human-in-the-Loop Studio - Design Document

**Status:** 🏗️ In Design
**Target:** Interactive ML workflows with conversational AI
**Platform:** Streamlit + Jupyter Extension

---

## Executive Summary

Stage 6 transforms AutoXGBoost from a code-first library into an **interactive ML studio** where data scientists, analysts, and business users can collaborate through:

1. **Conversational AI Interface** - Chat with your model using natural language
2. **Visual Pipeline Editor** - Drag-and-drop data transformation workflows
3. **Interactive Tuning** - Real-time hyperparameter exploration
4. **Guided Suggestions** - AI-powered recommendations for feature engineering
5. **Experiment Management** - Compare, rollback, and share experiments

**Key Innovation:** Bridge the gap between code-first ML and no-code tools with **AI-assisted workflows**.

---

## Architecture Overview

### Component Structure

```
Stage 6: Human-in-the-Loop Studio
│
├── Conversational Interface
│   ├── LLM Integration (Claude, GPT-4, local models)
│   ├── Intent Recognition (train, explain, tune, analyze)
│   ├── Context Management (conversation state, history)
│   └── Response Generation (with code snippets, visualizations)
│
├── Visual Pipeline Editor
│   ├── Node-based Editor (React Flow / Streamlit components)
│   ├── Data Transformation Nodes (filter, aggregate, join)
│   ├── Feature Engineering Nodes (temporal, encoding, scaling)
│   └── Model Training Nodes (AutoXGB, TemporalForecaster)
│
├── Interactive Tuning Studio
│   ├── Parameter Space Visualization
│   ├── Real-time Training Progress
│   ├── Parallel Experiment Tracking
│   └── Hyperparameter Importance Analysis
│
├── Guided Suggestions Engine
│   ├── Feature Quality Analyzer
│   ├── Missing Feature Detector
│   ├── Automated Feature Generation
│   └── Best Practice Recommendations
│
├── Experiment Management
│   ├── Version Control (experiments, models, data)
│   ├── Comparison Dashboard (side-by-side metrics)
│   ├── Rollback Capabilities
│   └── Export/Share Functionality
│
└── Collaboration Features
    ├── Annotations (dataset, features, results)
    ├── Comments (on experiments, decisions)
    ├── Team Workspaces
    └── Activity Feed
```

---

## Core Features

### 1. Conversational AI Interface

**User Experience:**
```
User: "Train a classifier on my customer churn data"
Assistant: "I'll train a classification model. I see you have:
            - 15,000 customers
            - 42 features
            - 23% churn rate (imbalanced)

            Recommendations:
            1. Use SMOTE for balancing
            2. Feature importance analysis recommended
            3. Start with 100 optimization trials

            Proceed? [Yes] [Customize] [Cancel]"

User: "Yes, and include SHAP explanations"
Assistant: "Starting training with:
            ✓ Class balancing (SMOTE)
            ✓ 100 Optuna trials
            ✓ SHAP analysis enabled

            [Progress: 45/100 trials, Best F1: 0.82]"
```

**Implementation:**
- **LLM Provider**: Support Claude, GPT-4, or local models (Llama)
- **Intent Classification**: Regex + LLM-based intent detection
- **Context**: Maintain conversation history and session state
- **Actions**: Map intents to AutoXGB operations

**File:** `src/autoxgb/ui/conversational.py`

### 2. Visual Pipeline Editor

**User Experience:**
```
[Data Source] → [Filter] → [Feature Engineering] → [Model] → [Evaluation]
     ↓              ↓              ↓                  ↓           ↓
  Upload CSV   Age > 18    AutoTemporal        AutoXGBTrainer   SHAP
                          + HolidayFeats                        + Metrics
```

**Features:**
- Drag-and-drop node editor
- Real-time data preview at each step
- Parameter configuration per node
- Pipeline templates (classification, forecasting, etc.)
- Export to Python code

**Implementation:**
- **Frontend**: Streamlit with custom components or React Flow
- **Backend**: Pipeline execution engine
- **Nodes**: Extensible node system for custom operations

**File:** `src/autoxgb/ui/pipeline_editor.py`

### 3. Interactive Hyperparameter Tuning

**User Experience:**
```
┌─────────────────────────────────────┐
│ Hyperparameter Tuning Studio       │
├─────────────────────────────────────┤
│ Learning Rate:  [=====>     ] 0.05  │
│ Max Depth:      [====>      ] 6     │
│ N Estimators:   [======>    ] 150   │
│                                     │
│ Current Score: 0.847 (F1)           │
│ Best Score:    0.851 (trial #23)    │
│                                     │
│ [Real-time Chart: Score vs Trial]  │
│ [Parameter Importance Heatmap]      │
└─────────────────────────────────────┘
```

**Features:**
- Live training progress
- Interactive parameter sliders
- Visualization of parameter importance
- Quick experiment snapshots
- Compare multiple runs

**File:** `src/autoxgb/ui/tuning_studio.py`

### 4. Guided Suggestions Engine

**User Experience:**
```
💡 Suggestions for your dataset:

1. **Missing Features Detected**
   - No temporal features found (date column: 'order_date')
   - ✨ Generate lag features? [1-click]

2. **Data Quality Issues**
   - 'income' has 15% missing values
   - ✨ Apply median imputation? [1-click]

3. **Feature Engineering Opportunities**
   - 'customer_id' could be used for RFM features
   - ✨ Generate RFM features? [1-click]

4. **Model Optimization**
   - Dataset is imbalanced (18% positive class)
   - ✨ Apply SMOTE balancing? [1-click]
```

**Intelligence:**
- Pattern recognition for common issues
- Best practice recommendations
- Automated feature generation suggestions
- Data quality alerts

**File:** `src/autoxgb/ui/suggestions.py`

### 5. Experiment Management

**User Experience:**
```
┌────────────────────────────────────────────────┐
│ Experiments                          [+New]    │
├────────────────────────────────────────────────┤
│ #42  Sales Forecast v3      0.85 MASE  Today  │
│ #41  Sales Forecast v2      0.91 MASE  Yesterday│
│ #40  Customer Churn         0.82 F1    2d ago │
├────────────────────────────────────────────────┤
│ Compare: [#42] vs [#41]  [View Comparison]    │
│ Actions: [Rollback] [Export] [Share] [Archive]│
└────────────────────────────────────────────────┘
```

**Features:**
- Automatic experiment tracking
- Side-by-side comparison
- One-click rollback
- Export experiments as code
- Share with team

**File:** `src/autoxgb/ui/experiments.py`

---

## Technical Specifications

### Tech Stack

**Frontend:**
- **Primary**: Streamlit (interactive dashboards)
- **Extension**: Jupyter widgets (notebook integration)
- **Optional**: React (advanced visualizations)

**Backend:**
- **LLM Integration**: LangChain or direct API calls
- **State Management**: Streamlit session state
- **Caching**: Streamlit cache decorators
- **Storage**: Local files + SQLite for experiments

**Dependencies:**
```toml
[tool.poetry.dependencies]
streamlit = "^1.28.0"
langchain = "^0.1.0"  # For LLM orchestration
openai = "^1.3.0"  # GPT integration
anthropic = "^0.8.0"  # Claude integration
streamlit-chat = "^0.1.1"  # Chat interface
plotly = "^5.18.0"  # Interactive visualizations
ipywidgets = "^8.1.0"  # Jupyter integration
```

### Data Flow

```
User Input (Chat/UI)
    ↓
Intent Recognition
    ↓
Action Mapping
    ↓
AutoXGB Operations
    ↓
Results + Suggestions
    ↓
UI Update + LLM Response
```

### API Design

**Conversational Interface:**
```python
from autoxgb.ui import ConversationalAssistant

assistant = ConversationalAssistant(
    llm_provider="claude",  # or "gpt4", "local"
    api_key="...",
    context_window=10  # messages to remember
)

response = assistant.chat("Train a forecaster on sales.csv")
# Returns: structured response with actions + UI elements
```

**Pipeline Editor:**
```python
from autoxgb.ui import PipelineEditor

editor = PipelineEditor()
editor.add_node("data_source", type="csv", path="data.csv")
editor.add_node("filter", condition="age > 18")
editor.add_node("features", type="auto_temporal")
editor.add_node("model", type="forecaster", horizon=30)

# Execute pipeline
results = editor.execute()

# Export to code
code = editor.to_python()
```

**Suggestions Engine:**
```python
from autoxgb.ui import SuggestionsEngine

engine = SuggestionsEngine()
suggestions = engine.analyze(dataframe)

for suggestion in suggestions:
    print(f"{suggestion.type}: {suggestion.description}")
    if st.button(f"Apply {suggestion.id}"):
        dataframe = suggestion.apply(dataframe)
```

---

## Implementation Phases

### Phase 1: Conversational Interface (Week 1-2)
**Priority:** High
**Complexity:** Medium

**Tasks:**
1. Set up LLM integration (Claude/GPT-4)
2. Create intent recognition system
3. Build chat UI in Streamlit
4. Implement basic commands:
   - Train model
   - Generate forecast
   - Explain predictions
   - Show metrics
5. Add conversation history

**Deliverable:** Working chat interface for basic AutoXGB operations

### Phase 2: Guided Suggestions (Week 3)
**Priority:** High
**Complexity:** Low

**Tasks:**
1. Create feature quality analyzer
2. Build missing feature detector
3. Implement 1-click feature generation
4. Add data quality warnings
5. Create suggestion cards in UI

**Deliverable:** Smart suggestions appearing automatically

### Phase 3: Interactive Tuning Studio (Week 4)
**Priority:** Medium
**Complexity:** Medium

**Tasks:**
1. Build real-time training dashboard
2. Add interactive parameter controls
3. Create live optimization charts
4. Implement trial comparison
5. Add quick experiment snapshots

**Deliverable:** Interactive tuning interface

### Phase 4: Experiment Management (Week 5)
**Priority:** Medium
**Complexity:** Low

**Tasks:**
1. Set up experiment tracking database
2. Build comparison dashboard
3. Implement rollback functionality
4. Add export/share features
5. Create experiment timeline

**Deliverable:** Full experiment lifecycle management

### Phase 5: Visual Pipeline Editor (Week 6-7)
**Priority:** Low (nice-to-have)
**Complexity:** High

**Tasks:**
1. Build node-based editor
2. Create node library (data, features, models)
3. Implement pipeline execution
4. Add code export
5. Create pipeline templates

**Deliverable:** Visual workflow builder

### Phase 6: Jupyter Extension (Week 8)
**Priority:** Low
**Complexity:** Medium

**Tasks:**
1. Create Jupyter widgets
2. Implement magic commands
3. Add inline visualizations
4. Build quick action buttons
5. Package as extension

**Deliverable:** AutoXGB Jupyter extension

---

## User Personas

### 1. Data Scientist (Primary)
**Needs:**
- Quick experimentation
- Hyperparameter tuning
- Code export for production
- Experiment tracking

**Use Case:** "I want to quickly test different models and export the best one to production code"

### 2. Business Analyst (Secondary)
**Needs:**
- No-code forecasting
- Guided workflows
- Visual results
- Easy sharing

**Use Case:** "I need to create a sales forecast without writing code"

### 3. ML Engineer (Tertiary)
**Needs:**
- Pipeline reproducibility
- Collaboration features
- Version control
- Production deployment

**Use Case:** "I want to collaborate with data scientists and deploy their models"

---

## Success Metrics

### Quantitative
- **Adoption**: 50+ active users in first month
- **Engagement**: Average session > 15 minutes
- **Retention**: 40% weekly active users
- **Productivity**: 50% faster model development vs code-only

### Qualitative
- User satisfaction > 4/5 stars
- Positive feedback on conversational interface
- Reduced time-to-first-model for new users
- Improved collaboration between team members

---

## Risks & Mitigation

### Risk 1: LLM Cost
**Impact:** High
**Mitigation:**
- Support local models (Llama)
- Cache common responses
- Rate limiting per user
- Tiered access (free/premium)

### Risk 2: Complexity
**Impact:** Medium
**Mitigation:**
- Phased rollout
- Focus on core features first
- Extensive user testing
- Clear onboarding

### Risk 3: Performance
**Impact:** Medium
**Mitigation:**
- Async operations
- Progress indicators
- Background processing
- Caching aggressively

---

## Dependencies

### External Services
- **LLM**: Claude API or GPT-4 API (optional: local Llama)
- **Storage**: Local filesystem or optional cloud (S3)
- **Analytics**: Optional (Mixpanel, Amplitude)

### Internal Components
- All Stage 1-5 components
- Streamlit app infrastructure
- Reporting modules

---

## Next Steps

1. ✅ **Design document completed**
2. 🏗️ **Create conversational interface prototype**
3. 🏗️ **Build suggestion engine**
4. 📋 **User testing with data scientists**
5. 📋 **Iterate based on feedback**

---

## Appendix: Example Conversations

### Example 1: Training a Model
```
User: "I have customer data in customers.csv, can you help me predict churn?"