"""
Demo of Stage 6: Human-in-the-Loop Studio

This demonstrates the conversational AI and suggestions engine.
"""

import numpy as np
import pandas as pd

# Create sample sales data with some issues
print("=" * 80)
print("Stage 6: Human-in-the-Loop Studio - Demo")
print("=" * 80)

# Generate sample dataset with various issues
np.random.seed(42)

dates = pd.date_range('2023-01-01', periods=200, freq='D')
data = {
    'date': dates,
    'sales': np.random.normal(1000, 200, 200) + np.arange(200) * 2,  # Trend
    'marketing_spend': np.random.uniform(500, 2000, 200),
    'day_of_week': dates.dayofweek,
    'is_weekend': (dates.dayofweek >= 5).astype(int),
    'temperature': np.random.normal(20, 5, 200),
    'region': np.random.choice(['North', 'South', 'East', 'West'], 200),
    'category': np.random.choice(['A', 'B', 'C'], 200),
}

# Add some issues intentionally
data['sales'][10:15] = np.nan  # Missing values
data['temperature'][100:110] = np.random.normal(40, 2, 10)  # Outliers

df = pd.DataFrame(data)

print(f"\nCreated dataset: {len(df)} rows, {len(df.columns)} columns")
print(f"Date range: {df['date'].min()} to {df['date'].max()}")

# Demo 1: Suggestions Engine
print("\n" + "=" * 80)
print("Demo 1: Suggestions Engine")
print("=" * 80)

from autoxgb.ui.suggestions import SuggestionsEngine

engine = SuggestionsEngine()
suggestions = engine.analyze(df, target_col='sales')

print(f"\nFound {len(suggestions)} suggestions:\n")
print(engine.format_suggestions())

# Show high priority suggestions
from autoxgb.ui.suggestions import Priority
high_priority = engine.get_suggestions_by_priority(Priority.HIGH)
print(f"\n🔴 {len(high_priority)} high priority suggestions")

# Demo 2: Conversational Assistant
print("\n" + "=" * 80)
print("Demo 2: Conversational Assistant")
print("=" * 80)

from autoxgb.ui.conversational import ConversationalAssistant

assistant = ConversationalAssistant(llm_provider="local")
assistant.load_dataset(df, "sales_data.csv")
assistant.set_target("sales")
assistant.set_timestamp("date")

# Example conversations
conversations = [
    "Analyze my dataset",
    "Train a forecasting model",
    "What are the most important features?",
    "Generate a 30-day forecast",
]

for user_msg in conversations:
    print(f"\n👤 User: {user_msg}")
    response = assistant.chat(user_msg)
    print(f"🤖 Assistant: {response['message'][:200]}...")

    if response.get('actions'):
        print(f"\n   Available actions:")
        for action in response['actions']:
            print(f"   - [{action['label']}]")

# Demo 3: Intent Detection
print("\n" + "=" * 80)
print("Demo 3: Intent Detection Examples")
print("=" * 80)

test_messages = [
    "Train a classifier on my customer churn data",
    "Generate a 7-day forecast with confidence intervals",
    "Why did the model predict this customer would churn?",
    "Show me feature importance",
    "Optimize the hyperparameters",
    "Compare model v1 with model v2",
]

print("\nTesting intent detection:")
for msg in test_messages:
    intent, params = assistant._detect_intent(msg)
    print(f"\n'{msg}'")
    print(f"  → Intent: {intent.value}")
    print(f"  → Parameters: {params}")

# Demo 4: Contextual Suggestions
print("\n" + "=" * 80)
print("Demo 4: Context-Aware Suggestions")
print("=" * 80)

from autoxgb.ui.suggestions import SuggestionType

# Get suggestions by type
temporal_sugs = engine.get_suggestions_by_type(SuggestionType.MISSING_FEATURES)
quality_sugs = engine.get_suggestions_by_type(SuggestionType.DATA_QUALITY)
opt_sugs = engine.get_suggestions_by_type(SuggestionType.MODEL_OPTIMIZATION)

print(f"\n📊 Suggestion breakdown:")
print(f"  - Missing features: {len(temporal_sugs)}")
print(f"  - Data quality issues: {len(quality_sugs)}")
print(f"  - Optimization opportunities: {len(opt_sugs)}")

# Demo 5: Guided Workflow
print("\n" + "=" * 80)
print("Demo 5: Guided Workflow Example")
print("=" * 80)

print("\nSimulating guided workflow:")
print("1. User uploads data → Suggestions appear automatically")
print("2. User clicks 'Apply temporal features' → Features generated")
print("3. User clicks 'Train model' → Training starts with progress")
print("4. Model completes → SHAP explanations generated")
print("5. User asks 'Why?' → Detailed explanation provided")

print("\n💡 This workflow happens through natural conversation!")

# Demo 6: Quick Actions
print("\n" + "=" * 80)
print("Demo 6: Quick Action Responses")
print("=" * 80)

quick_actions = [
    ("help", "Show help menu"),
    ("analyze", "Analyze dataset"),
    ("train", "Start training"),
]

print("\nQuick action responses:")
for action, description in quick_actions:
    response = assistant.chat(action)
    print(f"\n'{action}' → {description}")
    print(f"  Response: {response['message'][:100]}...")
    print(f"  Actions available: {len(response.get('actions', []))}")

# Summary
print("\n" + "=" * 80)
print("Summary")
print("=" * 80)

print("""
Stage 6 Human-in-the-Loop Studio provides:

✅ **Conversational Interface**
   - Natural language interaction
   - Context-aware responses
   - Intent recognition
   - Action suggestions

✅ **Intelligent Suggestions**
   - Automatic issue detection
   - Feature engineering recommendations
   - Data quality warnings
   - Best practice guidance

✅ **Guided Workflows**
   - Step-by-step assistance
   - One-click actions
   - Progress tracking
   - Explanation on demand

✅ **User-Friendly**
   - No code required for common tasks
   - Quick actions for experts
   - Helpful error messages
   - Context preservation

**Next Steps:**
1. Launch Streamlit UI: `streamlit run src/autoxgb/ui/pages/chat.py`
2. Upload your data and start chatting
3. Follow suggestions to improve your model
4. Export to production-ready code

🚀 Making ML accessible to everyone!
""")

print("=" * 80)
print("Demo Complete!")
print("=" * 80)
