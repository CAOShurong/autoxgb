# AutoXGBoost Studio - User Guide

**Version:** 0.6.0
**Last Updated:** 2025-11-16

---

## Overview

**AutoXGBoost Studio** is a unified, interactive interface that brings together all Stage 6 Human-in-the-Loop capabilities into one cohesive application. Built with Streamlit, the Studio provides a no-code option for building ML models while maintaining full flexibility for experts.

### What is the Studio?

The Studio is a single-page application that combines:
- 💬 **Conversational AI** - Chat with your data in natural language
- 💡 **Intelligent Suggestions** - Automatic issue detection and recommendations
- 📊 **Data Explorer** - Interactive data preview and statistics
- 🎯 **Model Training** - Configure and train models with one click
- 📈 **Results Visualization** - View performance metrics and forecasts

**Key Innovation:** All ML capabilities accessible through a beautiful, unified interface - no code required for common tasks!

---

## Getting Started

### Installation

1. **Install AutoXGBoost with UI dependencies:**
```bash
poetry install -E ui
```

This installs Streamlit and all required UI dependencies.

2. **Launch the Studio:**
```bash
poetry run streamlit run src/autoxgb/ui/studio.py
```

3. **Open your browser:**
The Studio will automatically open at `http://localhost:8501`

---

## Interface Overview

The Studio is organized into **3 main tabs** with a persistent **sidebar** for data management.

### Sidebar: Data Management

**📁 Data Upload**
- Upload CSV or Parquet files
- Automatic format detection
- Instant dataset analysis

**📊 Dataset Info**
- Row and column counts
- Memory usage
- File name display

**🎯 Configuration**
- Select target column (what to predict)
- Select timestamp column (for forecasting)
- Quick statistics view

**⚙️ Settings**
- Toggle suggestions panel
- Toggle chat panel
- Enable/disable auto-analysis

---

## Tab 1: Chat & Suggestions

This is your primary workspace for interactive ML.

### 💬 Chat Panel (Left Side)

**What You Can Do:**
- Ask questions about your data
- Request model training
- Get explanations
- Generate forecasts
- Analyze data quality

**Example Conversations:**

```
👤: "Analyze my dataset"
🤖: I see 1,000 rows with 12 columns.
    Here's what I found:
    - 3 numeric columns
    - 2 categorical columns
    - 1 date column
    [Show Statistics] [Find Issues]

👤: "Train a forecaster for the next 30 days"
🤖: I'll train a temporal forecaster with these settings:
    - Target: sales
    - Horizon: 30 days
    - Frequency: Daily

    Recommendations:
    ✓ Generate temporal features
    ✓ Include holiday calendar
    [Start Training] [Customize]

👤: "Why did sales drop on Jan 15?"
🤖: Based on SHAP analysis, the drop was primarily due to:
    - Temperature decrease (-15%)
    - Weekend effect (-8%)
    - Marketing spend reduction (-5%)
    [Show Details] [View Chart]
```

**Supported Intents:**
- `TRAIN_MODEL` - "Train a classifier"
- `FORECAST` - "Generate 30-day forecast"
- `EXPLAIN` - "Why did this happen?"
- `ANALYZE_DATA` - "Show me statistics"
- `TUNE_PARAMETERS` - "Optimize hyperparameters"
- `COMPARE_MODELS` - "Compare versions"
- `HELP` - "What can you do?"

### 💡 Suggestions Panel (Right Side)

**Automatic Analysis:**
When you upload data, the suggestions engine automatically:
- Detects missing features
- Identifies data quality issues
- Recommends feature engineering
- Suggests model optimizations
- Provides best practices

**Suggestion Categories:**

1. **🔍 Missing Features**
   - Temporal features from dates
   - Derived features opportunities
   - Interaction terms

2. **⚠️ Data Quality**
   - Missing values (with severity)
   - Data type mismatches
   - Outliers detection

3. **🛠️ Feature Engineering**
   - Categorical encoding needed
   - High correlation pairs
   - Scaling recommendations

4. **🎯 Model Optimization**
   - Class imbalance detection
   - Balancing strategies
   - Configuration tuning

5. **✨ Best Practices**
   - General ML recommendations
   - AutoXGB-specific tips

**Priority Levels:**
- 🔴 **CRITICAL** - Must fix before training
- 🟠 **HIGH** - Strongly recommended
- 🟡 **MEDIUM** - Should consider
- 🔵 **LOW** - Nice to have

**Filtering:**
Use the filters to focus on:
- Specific priority levels
- Specific suggestion types
- Urgent issues only

**Example Suggestions:**
```
💡 6 Suggestions Found

🔴 CRITICAL: Target column has 45% missing values
- This will severely impact model performance
- Impact: Drop rows or use advanced imputation

🟠 HIGH: Generate temporal features from 'date'
- Date column detected but no temporal features
- Impact: +20-40% forecast accuracy improvement

🔵 LOW: 3 categorical columns need encoding
- 'region', 'category', 'product_type'
- Impact: Apply one-hot encoding for compatibility
```

---

## Tab 2: Data Explorer

Interactive data exploration without code.

### 📊 Preview Tab

**Features:**
- Adjustable row display (5-100 rows)
- Full-width table view
- Column sorting and filtering
- Searchable columns

**Usage:**
1. Use slider to select number of rows
2. Click column headers to sort
3. Inspect data quality visually

### 📈 Statistics Tab

**Numeric Columns:**
- Count, mean, std, min, max
- Quartiles (25%, 50%, 75%)
- Auto-generated by pandas `.describe()`

**Categorical Columns:**
- Value counts for each column
- Top 10 most frequent values
- Unique value counts

**Usage:**
- Identify distributions
- Spot outliers
- Understand data ranges

### 🔍 Columns Tab

**Column Information Table:**
- Column name
- Data type
- Non-null count
- Null count and percentage
- Unique value count

**Usage:**
- Quick overview of all columns
- Identify data quality issues
- Plan preprocessing steps

---

## Tab 3: Training & Results

Configure and run model training, then view results.

### 🎯 Training Panel (Left Side)

**Task Selection:**
- **Auto-detect** - Let AutoXGB determine the task
- **Classification** - Binary or multi-class classification
- **Regression** - Continuous value prediction
- **Forecasting** - Time-series forecasting

**Training Settings:**

For **Classification/Regression:**
- **Optimization Trials** (10-200) - More trials = better model
- **Test Size** (0.1-0.4) - Train/test split ratio
- **Cross-validation** - Enable time-aware CV
- **CV Folds** (3-10) - Number of validation folds

For **Forecasting:**
- **Forecast Horizon** (1-365) - Steps to predict
- **Frequency** - D (daily), W (weekly), M (monthly), H (hourly)
- **Optimization Trials** - Hyperparameter tuning iterations
- **Test Size** - Validation split ratio

**Training Process:**
1. Select task type
2. Configure settings
3. Click "🚀 Start Training"
4. Monitor progress
5. View results in right panel

### 📊 Results Panel (Right Side)

**What You'll See:**
- Performance metrics
- Feature importance
- SHAP explanations
- Forecast visualizations
- Confidence intervals

**Model Comparison:**
- Compare different model versions
- View metric improvements
- Track experiment history

---

## Complete Workflow Example

Here's a typical workflow in the Studio:

### Step 1: Upload Data
1. Click "Upload Dataset" in sidebar
2. Select your CSV/Parquet file
3. Wait for automatic analysis

### Step 2: Review Suggestions
1. Check the Suggestions panel
2. Review critical issues first
3. Apply recommended fixes
4. Click "Apply Fix" buttons

### Step 3: Configure Target
1. Select target column in sidebar
2. For forecasting, select timestamp
3. View updated suggestions

### Step 4: Chat Exploration
1. Ask: "Analyze my dataset"
2. Review statistics and issues
3. Ask: "What features should I create?"
4. Follow recommendations

### Step 5: Train Model
1. Go to "Training & Results" tab
2. Select task type
3. Configure settings
4. Click "Start Training"
5. Monitor progress

### Step 6: Review Results
1. Check performance metrics
2. View feature importance
3. Generate forecasts
4. Export results

### Step 7: Iterate
1. Return to Chat
2. Ask: "How can I improve?"
3. Apply new suggestions
4. Retrain and compare

---

## Keyboard Shortcuts

- **Tab Navigation**: Use tab labels to switch panels
- **Chat Input**: Press Enter to send message
- **Sidebar**: Click anywhere to expand/collapse

---

## Tips & Best Practices

### For Data Scientists

**Faster Exploration:**
- Use chat for quick experiments
- Let suggestions guide feature engineering
- Compare multiple model versions quickly

**Code Export:**
- Convert conversations to production code (coming soon)
- Use Studio for prototyping, then export

### For Analysts

**No-Code ML:**
- Upload data, chat with it, train models
- No Python knowledge required
- Guided workflows for every step

**Understanding Results:**
- Ask "Why?" to get SHAP explanations
- Suggestions explain impact clearly
- Visual feedback at every step

### For Teams

**Collaboration:**
- Share suggestions across team
- Document model decisions in chat
- Reproducible workflows

**Best Practices:**
- Follow suggestions priority order
- Address critical issues first
- Use auto-analysis on every upload

---

## Troubleshooting

### "No module named 'streamlit'"

**Solution:**
```bash
poetry install -E ui
```

### Studio Won't Launch

**Check:**
1. Poetry environment activated
2. UI dependencies installed
3. Port 8501 not in use

**Try:**
```bash
poetry run streamlit run src/autoxgb/ui/studio.py --server.port 8502
```

### Dataset Won't Upload

**Common Issues:**
- File too large (>200MB)
- Unsupported format
- Encoding issues

**Solutions:**
- Use Parquet for large files
- Check CSV encoding (use UTF-8)
- Try smaller sample first

### Suggestions Not Appearing

**Check:**
1. Dataset uploaded successfully
2. "Show Suggestions" enabled in settings
3. Target column selected

### Chat Not Responding

**Verify:**
1. Dataset loaded
2. Message sent (press Enter)
3. No errors in terminal

---

## Advanced Features

### Context Preservation

The Studio maintains conversation context:
- Remembers loaded dataset
- Tracks target and timestamp
- Stores chat history
- Preserves suggestions

### Intent Detection

The chat uses pattern matching to detect:
- Training requests
- Analysis questions
- Explanation requests
- Forecasting commands
- Comparison tasks

### Priority Filtering

Filter suggestions by:
- Multiple priority levels
- Multiple suggestion types
- Urgent issues only

---

## Comparison: Studio vs Code

### With Studio (No Code)
```
1. Upload CSV
2. Chat: "Train a forecaster"
3. Click suggested actions
4. View results

Time: 2 minutes
```

### With Code (Traditional)
```python
from autoxgb import AutoXGBTrainer
import pandas as pd

df = pd.read_csv("data.csv")
# Analyze data manually
# Engineer features manually
# Configure trainer manually
trainer = AutoXGBTrainer(task='forecasting')
trainer.fit_temporal(...)
# Write visualization code
# Interpret results manually

Time: 30-60 minutes
```

**Studio Advantage:** 15-30x faster for common tasks!

---

## Future Features

Coming in future updates:

**Phase 4: Interactive Tuning**
- Real-time hyperparameter sliders
- Live performance updates
- Trial visualization

**Phase 5: Experiment Management**
- Save/load experiments
- Compare model versions
- One-click rollback

**Phase 6: Visual Pipeline Editor**
- Drag-and-drop workflow builder
- Custom feature engineering
- Pipeline templates

**Phase 7: Jupyter Extension**
- Magic commands in notebooks
- Inline widgets
- Cell output integration

---

## FAQ

**Q: Do I need to know Python?**
A: No! The Studio is designed for non-technical users. Everything can be done through chat and clicks.

**Q: Can I still write code?**
A: Yes! Use the Python API for full programmatic control. The Studio is an additional option, not a replacement.

**Q: Does it work offline?**
A: Yes! The conversational AI works locally without external APIs. LLM integration is optional.

**Q: How accurate are the suggestions?**
A: Suggestions are based on established ML best practices and statistical analysis. They provide guidance, not guarantees.

**Q: Can I export my work?**
A: Model export is available now. Full workflow export (code generation) is planned for a future update.

**Q: Is my data secure?**
A: Data stays local on your machine. No uploads to external services (unless you enable optional LLM integration).

---

## Support & Resources

- **Documentation**: [STAGE6_DESIGN.md](STAGE6_DESIGN.md)
- **Examples**: [examples/stage6_demo.py](examples/stage6_demo.py)
- **Issues**: [GitHub Issues](https://github.com/esploro-group/autoxgb/issues)
- **Discussions**: [GitHub Discussions](https://github.com/esploro-group/autoxgb/discussions)

---

## Conclusion

**AutoXGBoost Studio** makes enterprise-grade ML accessible to everyone. Whether you're a data scientist looking for faster exploration or an analyst building your first model, the Studio provides intelligent guidance every step of the way.

**Start building better models, faster!** 🚀

---

*Studio Guide v1.0 | Last updated: 2025-11-16*
