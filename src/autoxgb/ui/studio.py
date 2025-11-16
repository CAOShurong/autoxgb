"""AutoXGBoost Studio - Unified Interactive ML Interface.

A comprehensive Streamlit application that combines conversational AI,
intelligent suggestions, data exploration, model training, and results
visualization into one cohesive interface.
"""

import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Optional

from autoxgb.ui.conversational import ConversationalAssistant, Intent
from autoxgb.ui.suggestions import SuggestionsEngine, Priority, SuggestionType
from autoxgb import AutoXGBTrainer
import matplotlib.pyplot as plt
import io
import base64
import json
import pickle
from datetime import datetime


def initialize_session_state():
    """Initialize all session state variables."""
    if 'assistant' not in st.session_state:
        st.session_state.assistant = ConversationalAssistant(llm_provider="local")

    if 'suggestions_engine' not in st.session_state:
        st.session_state.suggestions_engine = SuggestionsEngine()

    if 'messages' not in st.session_state:
        st.session_state.messages = []
        # Add welcome message
        st.session_state.messages.append({
            'role': 'assistant',
            'content': """👋 Welcome to **AutoXGBoost Studio**!

I'm your AI assistant for building ML models. I can help you:
- 📊 Analyze and explore your data
- 🎯 Train classification, regression, and forecasting models
- 💡 Get intelligent suggestions for improvements
- 📈 Generate forecasts with confidence intervals
- 🔍 Explain model predictions

Upload a dataset to get started, or ask me anything!""",
            'actions': []
        })

    if 'suggestions' not in st.session_state:
        st.session_state.suggestions = []

    if 'dataset' not in st.session_state:
        st.session_state.dataset = None

    if 'dataset_name' not in st.session_state:
        st.session_state.dataset_name = None

    if 'trained_model' not in st.session_state:
        st.session_state.trained_model = None

    if 'training_results' not in st.session_state:
        st.session_state.training_results = None

    if 'training_history' not in st.session_state:
        st.session_state.training_history = []

    if 'current_forecast' not in st.session_state:
        st.session_state.current_forecast = None


def render_header():
    """Render the Studio header."""
    st.set_page_config(
        page_title="AutoXGBoost Studio",
        page_icon="🚀",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    st.title("🚀 AutoXGBoost Studio")
    st.markdown("**Human-in-the-Loop Machine Learning Platform**")
    st.markdown("---")


def render_sidebar():
    """Render the sidebar with data upload and settings."""
    with st.sidebar:
        st.header("📁 Data")

        # File upload
        uploaded_file = st.file_uploader(
            "Upload Dataset",
            type=['csv', 'parquet'],
            help="Upload a CSV or Parquet file"
        )

        if uploaded_file is not None:
            try:
                # Load data
                if uploaded_file.name.endswith('.csv'):
                    df = pd.read_csv(uploaded_file)
                else:
                    df = pd.read_parquet(uploaded_file)

                # Update session state
                st.session_state.dataset = df
                st.session_state.dataset_name = uploaded_file.name
                st.session_state.assistant.load_dataset(df, uploaded_file.name)

                st.success(f"✅ Loaded {len(df):,} rows × {len(df.columns)} columns")

                # Analyze dataset for suggestions
                with st.spinner("Analyzing dataset..."):
                    st.session_state.suggestions = st.session_state.suggestions_engine.analyze(
                        df,
                        target_col=st.session_state.assistant.context.target_column
                    )

            except Exception as e:
                st.error(f"❌ Error loading file: {e}")

        # Dataset info
        if st.session_state.dataset is not None:
            st.markdown("---")
            st.subheader("📊 Dataset Info")

            df = st.session_state.dataset
            st.info(f"**File:** {st.session_state.dataset_name}")
            st.metric("Rows", f"{len(df):,}")
            st.metric("Columns", len(df.columns))
            st.metric("Memory", f"{df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")

            # Column selection
            st.markdown("---")
            st.subheader("🎯 Configuration")

            target = st.selectbox(
                "Target Column",
                options=[None] + list(df.columns),
                help="Column to predict"
            )
            if target:
                st.session_state.assistant.set_target(target)
                # Re-analyze with target
                st.session_state.suggestions = st.session_state.suggestions_engine.analyze(df, target_col=target)

            timestamp = st.selectbox(
                "Timestamp Column (optional)",
                options=[None] + list(df.columns),
                help="For time-series forecasting"
            )
            if timestamp:
                st.session_state.assistant.set_timestamp(timestamp)

            # Quick stats
            if st.button("📈 Show Statistics"):
                st.session_state.show_stats = True

        # Settings
        st.markdown("---")
        st.subheader("⚙️ Settings")

        st.session_state.show_suggestions = st.checkbox("Show Suggestions", value=True)
        st.session_state.auto_analyze = st.checkbox("Auto-analyze uploads", value=True)
        st.session_state.show_chat = st.checkbox("Show Chat", value=True)

        # Experiment persistence
        st.markdown("---")
        st.subheader("💾 Experiment Management")

        # Save experiment
        if st.session_state.training_history:
            if st.button("💾 Save Experiments"):
                try:
                    # Create experiments directory
                    exp_dir = Path("experiments")
                    exp_dir.mkdir(exist_ok=True)

                    # Save experiment history
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    exp_file = exp_dir / f"experiments_{timestamp}.json"

                    # Serialize history (excluding non-serializable objects)
                    history_to_save = []
                    for exp in st.session_state.training_history:
                        exp_copy = exp.copy()
                        # Convert timestamp to string
                        if 'timestamp' in exp_copy:
                            exp_copy['timestamp'] = str(exp_copy['timestamp'])
                        history_to_save.append(exp_copy)

                    with open(exp_file, 'w') as f:
                        json.dump(history_to_save, f, indent=2)

                    st.success(f"✅ Saved to {exp_file}")

                except Exception as e:
                    st.error(f"❌ Save failed: {e}")

        # Load experiment
        exp_dir = Path("experiments")
        if exp_dir.exists():
            exp_files = list(exp_dir.glob("experiments_*.json"))
            if exp_files:
                selected_file = st.selectbox(
                    "Load Experiment",
                    options=[None] + [f.name for f in exp_files]
                )

                if selected_file and st.button("📂 Load"):
                    try:
                        with open(exp_dir / selected_file, 'r') as f:
                            loaded_history = json.load(f)

                        # Convert timestamps back
                        for exp in loaded_history:
                            if 'timestamp' in exp:
                                exp['timestamp'] = pd.Timestamp(exp['timestamp'])

                        st.session_state.training_history = loaded_history
                        st.success(f"✅ Loaded {len(loaded_history)} experiments")
                        st.rerun()

                    except Exception as e:
                        st.error(f"❌ Load failed: {e}")


def render_suggestions_panel():
    """Render the suggestions panel."""
    if not st.session_state.get('show_suggestions', True):
        return

    if not st.session_state.suggestions:
        return

    st.subheader("💡 Intelligent Suggestions")

    # Summary
    total = len(st.session_state.suggestions)
    critical = len([s for s in st.session_state.suggestions if s.priority == Priority.CRITICAL])
    high = len([s for s in st.session_state.suggestions if s.priority == Priority.HIGH])

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Suggestions", total)
    col2.metric("Critical", critical, delta_color="inverse")
    col3.metric("High Priority", high, delta_color="inverse")

    # Filters
    filter_col1, filter_col2 = st.columns(2)

    with filter_col1:
        priority_filter = st.multiselect(
            "Priority",
            options=[p.value for p in Priority],
            default=[Priority.CRITICAL.value, Priority.HIGH.value]
        )

    with filter_col2:
        type_filter = st.multiselect(
            "Type",
            options=[t.value for t in SuggestionType],
            default=[t.value for t in SuggestionType]
        )

    # Filter suggestions
    filtered = [
        s for s in st.session_state.suggestions
        if s.priority.value in priority_filter and s.type.value in type_filter
    ]

    # Display suggestions
    if filtered:
        for sug in filtered:
            priority_icon = {
                Priority.CRITICAL: "🔴",
                Priority.HIGH: "🟠",
                Priority.MEDIUM: "🟡",
                Priority.LOW: "🔵"
            }[sug.priority]

            type_icon = {
                SuggestionType.MISSING_FEATURES: "🔍",
                SuggestionType.DATA_QUALITY: "⚠️",
                SuggestionType.FEATURE_ENGINEERING: "🛠️",
                SuggestionType.MODEL_OPTIMIZATION: "🎯",
                SuggestionType.BEST_PRACTICE: "✨"
            }[sug.type]

            with st.expander(f"{priority_icon} {type_icon} {sug.title}", expanded=(sug.priority == Priority.CRITICAL)):
                st.markdown(f"**{sug.description}**")
                st.info(f"💡 Impact: {sug.impact}")

                if sug.action:
                    if st.button(f"Apply Fix", key=f"fix_{sug.id}"):
                        st.success("✅ Applied suggestion (implementation pending)")
    else:
        st.success("✅ No issues found matching your filters!")


def render_chat_panel():
    """Render the chat interface panel."""
    if not st.session_state.get('show_chat', True):
        return

    st.subheader("💬 Chat with Your Data")

    # Display chat history
    chat_container = st.container()
    with chat_container:
        for message in st.session_state.messages:
            with st.chat_message(message['role']):
                st.markdown(message['content'])

                # Show action buttons
                if message.get('actions'):
                    cols = st.columns(len(message['actions']))
                    for i, action in enumerate(message['actions']):
                        with cols[i]:
                            if st.button(action['label'], key=f"action_{message.get('msg_id', id(message))}_{i}"):
                                handle_action(action)

                # Show data if present
                if message.get('data') is not None:
                    st.dataframe(message['data'], use_container_width=True)

    # Chat input
    if prompt := st.chat_input("Ask me anything about your data..."):
        # Add user message
        st.session_state.messages.append({
            'role': 'user',
            'content': prompt,
            'msg_id': len(st.session_state.messages)
        })

        # Get assistant response
        with st.spinner("Thinking..."):
            response = st.session_state.assistant.chat(prompt)

        # Add assistant response
        st.session_state.messages.append({
            'role': 'assistant',
            'content': response['message'],
            'actions': response.get('actions', []),
            'data': response.get('data'),
            'msg_id': len(st.session_state.messages)
        })

        st.rerun()


def handle_action(action):
    """Handle action button clicks."""
    action_type = action.get('type', '')

    if action_type == 'show_stats':
        if st.session_state.dataset is not None:
            st.session_state.show_stats_modal = True

    elif action_type == 'train':
        st.info("🎯 Training model... (implementation pending)")
        # TODO: Implement actual training

    elif action_type == 'generate_forecast':
        st.info("📈 Generating forecast... (implementation pending)")
        # TODO: Implement forecasting

    else:
        st.info(f"Action '{action_type}' clicked (implementation pending)")


def render_data_panel():
    """Render data exploration panel."""
    if st.session_state.dataset is None:
        st.info("👈 Upload a dataset to get started")
        return

    df = st.session_state.dataset

    tab1, tab2, tab3 = st.tabs(["📊 Preview", "📈 Statistics", "🔍 Columns"])

    with tab1:
        st.subheader("Data Preview")

        # Rows to display
        n_rows = st.slider("Rows to display", 5, min(100, len(df)), 10)
        st.dataframe(df.head(n_rows), use_container_width=True)

    with tab2:
        st.subheader("Statistical Summary")

        # Numeric stats
        st.markdown("**Numeric Columns**")
        numeric_df = df.select_dtypes(include=[np.number])
        if len(numeric_df.columns) > 0:
            st.dataframe(numeric_df.describe(), use_container_width=True)
        else:
            st.info("No numeric columns found")

        # Categorical stats
        st.markdown("**Categorical Columns**")
        cat_df = df.select_dtypes(include=['object', 'category'])
        if len(cat_df.columns) > 0:
            for col in cat_df.columns[:5]:  # Limit to first 5
                st.markdown(f"**{col}**")
                st.write(df[col].value_counts().head(10))
        else:
            st.info("No categorical columns found")

    with tab3:
        st.subheader("Column Information")

        col_info = pd.DataFrame({
            'Column': df.columns,
            'Type': df.dtypes.astype(str),
            'Non-Null': df.count(),
            'Null': df.isnull().sum(),
            'Null %': (df.isnull().sum() / len(df) * 100).round(2),
            'Unique': df.nunique()
        })

        st.dataframe(col_info, use_container_width=True)


def render_training_panel():
    """Render model training panel."""
    st.subheader("🎯 Model Training")

    if st.session_state.dataset is None:
        st.info("Upload a dataset first")
        return

    context = st.session_state.assistant.context

    if not context.target_column:
        st.warning("⚠️ Please select a target column in the sidebar")
        return

    # Task selection
    task = st.radio(
        "Task Type",
        options=["Auto-detect", "Classification", "Regression", "Forecasting"],
        horizontal=True
    )

    # Training settings
    with st.expander("⚙️ Training Settings", expanded=True):
        col1, col2 = st.columns(2)

        with col1:
            n_trials = st.slider("Optimization Trials", 10, 200, 50)
            test_size = st.slider("Test Size", 0.1, 0.4, 0.2)

        with col2:
            if task == "Forecasting":
                horizon = st.number_input("Forecast Horizon", 1, 365, 30)
                frequency = st.selectbox("Frequency", ["D", "W", "M", "H"])
            else:
                cross_val = st.checkbox("Cross-validation", value=True)
                cv_folds = st.slider("CV Folds", 3, 10, 5) if cross_val else 5

    # Train button
    if st.button("🚀 Start Training", type="primary"):
        # Validate inputs
        if st.session_state.dataset is None:
            st.error("❌ No dataset loaded")
            return

        if not context.target_column:
            st.error("❌ Please select a target column")
            return

        try:
            df = st.session_state.dataset
            target_col = context.target_column

            # Determine actual task
            if task == "Auto-detect":
                # Simple heuristic: if unique values < 20, it's classification
                n_unique = df[target_col].nunique()
                if n_unique <= 20:
                    actual_task = "classification"
                else:
                    actual_task = "regression"
            else:
                actual_task = task.lower()

            # Show training configuration
            st.info(f"""
            **Training Configuration:**
            - Task: {actual_task}
            - Target: {target_col}
            - Rows: {len(df):,}
            - Features: {len(df.columns) - 1}
            - Trials: {n_trials}
            """)

            # Forecasting task
            if actual_task == "forecasting":
                if not context.timestamp_column:
                    st.error("❌ Please select a timestamp column for forecasting")
                    return

                with st.spinner(f"Training forecaster with {n_trials} trials..."):
                    trainer = AutoXGBTrainer(task='forecasting')

                    # Fit temporal model
                    trainer.fit_temporal(
                        data=df,
                        timestamp_col=context.timestamp_column,
                        target_col=target_col,
                        horizon=horizon,
                        frequency=frequency
                    )

                    # Generate forecast
                    forecast = trainer.predict_temporal(
                        steps=horizon,
                        return_intervals=True
                    )

                    # Store results
                    st.session_state.trained_model = trainer
                    st.session_state.current_forecast = forecast
                    st.session_state.training_results = {
                        'task': 'forecasting',
                        'target': target_col,
                        'timestamp': context.timestamp_column,
                        'horizon': horizon,
                        'frequency': frequency
                    }

                    # Add to history
                    st.session_state.training_history.append({
                        'timestamp': pd.Timestamp.now(),
                        'task': 'forecasting',
                        'target': target_col,
                        'horizon': horizon
                    })

                    st.success("✅ Forecasting model trained successfully!")
                    st.balloons()

            # Classification/Regression
            else:
                with st.spinner(f"Training {actual_task} model with {n_trials} trials..."):
                    # Prepare data
                    X = df.drop(columns=[target_col])
                    y = df[target_col]

                    # Train model
                    trainer = AutoXGBTrainer(task=actual_task, n_trials=n_trials)
                    trainer.fit(X, y)

                    # Get predictions on training data for metrics
                    predictions = trainer.predict(X)

                    # Calculate metrics
                    if actual_task == "classification":
                        from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
                        accuracy = accuracy_score(y, predictions)
                        f1 = f1_score(y, predictions, average='weighted')
                        precision = precision_score(y, predictions, average='weighted')
                        recall = recall_score(y, predictions, average='weighted')

                        metrics = {
                            'accuracy': accuracy,
                            'f1_score': f1,
                            'precision': precision,
                            'recall': recall
                        }
                    else:
                        from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
                        mse = mean_squared_error(y, predictions)
                        mae = mean_absolute_error(y, predictions)
                        r2 = r2_score(y, predictions)
                        rmse = np.sqrt(mse)

                        metrics = {
                            'rmse': rmse,
                            'mae': mae,
                            'r2_score': r2,
                            'mse': mse
                        }

                    # Store results
                    st.session_state.trained_model = trainer
                    st.session_state.training_results = {
                        'task': actual_task,
                        'target': target_col,
                        'n_trials': n_trials,
                        'metrics': metrics,
                        'predictions': predictions
                    }

                    # Add to history
                    st.session_state.training_history.append({
                        'timestamp': pd.Timestamp.now(),
                        'task': actual_task,
                        'target': target_col,
                        'metrics': metrics
                    })

                    st.success(f"✅ {actual_task.title()} model trained successfully!")
                    st.balloons()

        except Exception as e:
            st.error(f"❌ Training failed: {str(e)}")
            import traceback
            with st.expander("Error Details"):
                st.code(traceback.format_exc())


def render_results_panel():
    """Render results and visualization panel."""
    st.subheader("📊 Results & Visualizations")

    if st.session_state.trained_model is None:
        st.info("Train a model to see results")
        return

    results = st.session_state.training_results
    task = results['task']

    # Display metrics
    st.markdown("### 📈 Performance Metrics")

    if task == 'forecasting':
        # Forecasting results
        st.info(f"""
        **Forecasting Configuration:**
        - Target: {results['target']}
        - Timestamp: {results['timestamp']}
        - Horizon: {results['horizon']} steps
        - Frequency: {results['frequency']}
        """)

        # Display forecast
        if st.session_state.current_forecast is not None:
            forecast = st.session_state.current_forecast

            st.markdown("### 🔮 Forecast")

            if isinstance(forecast, dict):
                # Create forecast dataframe
                forecast_df = pd.DataFrame({
                    'Point Forecast': forecast['point_forecast'],
                    'Lower Bound': forecast.get('lower_bound', []),
                    'Upper Bound': forecast.get('upper_bound', [])
                })

                # Display table
                st.dataframe(forecast_df, use_container_width=True)

                # Plot forecast
                st.markdown("### 📊 Forecast Visualization")
                st.line_chart(forecast_df)

                # Download button
                csv = forecast_df.to_csv(index=False)
                st.download_button(
                    label="📥 Download Forecast CSV",
                    data=csv,
                    file_name="forecast.csv",
                    mime="text/csv"
                )
            else:
                st.dataframe(pd.DataFrame({'Forecast': forecast}))

    else:
        # Classification/Regression metrics
        metrics = results['metrics']

        # Display metrics in columns
        if task == 'classification':
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Accuracy", f"{metrics['accuracy']:.4f}")
            col2.metric("F1 Score", f"{metrics['f1_score']:.4f}")
            col3.metric("Precision", f"{metrics['precision']:.4f}")
            col4.metric("Recall", f"{metrics['recall']:.4f}")

        else:  # regression
            col1, col2, col3 = st.columns(3)
            col1.metric("RMSE", f"{metrics['rmse']:.4f}")
            col2.metric("MAE", f"{metrics['mae']:.4f}")
            col3.metric("R² Score", f"{metrics['r2_score']:.4f}")

        # Predictions preview
        st.markdown("### 🎯 Predictions Preview")
        if 'predictions' in results:
            pred_df = pd.DataFrame({
                'Actual': st.session_state.dataset[results['target']].values[:10],
                'Predicted': results['predictions'][:10]
            })
            st.dataframe(pred_df, use_container_width=True)

    # Model info
    st.markdown("### ℹ️ Model Information")
    trainer = st.session_state.trained_model

    st.info(f"""
    **Model Details:**
    - Task: {task.title()}
    - Target: {results['target']}
    - Training completed: ✅
    """)

    # Action buttons
    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("💾 Save Model"):
            try:
                model_path = f"model_{task}_{results['target']}.pkl"
                trainer.save(model_path)
                st.success(f"✅ Model saved to {model_path}")
            except Exception as e:
                st.error(f"❌ Save failed: {e}")

    with col2:
        if st.button("🔄 Train New Model"):
            st.session_state.trained_model = None
            st.session_state.training_results = None
            st.session_state.current_forecast = None
            st.rerun()

    with col3:
        if st.button("📝 Export Code"):
            st.session_state.show_code_export = True

    # Export to code
    if st.session_state.get('show_code_export', False):
        st.markdown("### 📝 Export to Python Code")

        # Generate code based on task
        if task == 'forecasting':
            code = f'''"""
Generated by AutoXGBoost Studio
Task: Time-Series Forecasting
Target: {results['target']}
Timestamp: {results['timestamp']}
Horizon: {results['horizon']}
"""

import pandas as pd
from autoxgb import AutoXGBTrainer

# Load your data
df = pd.read_csv("your_data.csv")

# Initialize trainer
trainer = AutoXGBTrainer(task='forecasting')

# Train temporal forecaster
trainer.fit_temporal(
    data=df,
    timestamp_col='{results['timestamp']}',
    target_col='{results['target']}',
    horizon={results['horizon']},
    frequency='{results['frequency']}'
)

# Generate forecast
forecast = trainer.predict_temporal(
    steps={results['horizon']},
    return_intervals=True
)

# Display results
print("Forecast:")
print(forecast['point_forecast'])
print("\\nLower Bound:")
print(forecast['lower_bound'])
print("\\nUpper Bound:")
print(forecast['upper_bound'])

# Save model
trainer.save("forecaster_model.pkl")
'''
        else:
            code = f'''"""
Generated by AutoXGBoost Studio
Task: {task.title()}
Target: {results['target']}
Trials: {results.get('n_trials', 50)}
"""

import pandas as pd
from autoxgb import AutoXGBTrainer
from sklearn.metrics import {'accuracy_score, f1_score' if task == 'classification' else 'mean_squared_error, r2_score'}

# Load your data
df = pd.read_csv("your_data.csv")

# Prepare features and target
X = df.drop(columns=['{results['target']}'])
y = df['{results['target']}']

# Initialize trainer
trainer = AutoXGBTrainer(
    task='{task}',
    n_trials={results.get('n_trials', 50)}
)

# Train model
trainer.fit(X, y)

# Make predictions
predictions = trainer.predict(X)

# Calculate metrics
{'accuracy = accuracy_score(y, predictions)' if task == 'classification' else 'rmse = mean_squared_error(y, predictions, squared=False)'}
{'f1 = f1_score(y, predictions, average="weighted")' if task == 'classification' else 'r2 = r2_score(y, predictions)'}

# Display results
{'print(f"Accuracy: {{accuracy:.4f}}")' if task == 'classification' else 'print(f"RMSE: {{rmse:.4f}}")'}
{'print(f"F1 Score: {{f1:.4f}}")' if task == 'classification' else 'print(f"R² Score: {{r2:.4f}}")'}

# Save model
trainer.save("{task}_model.pkl")
'''

        st.code(code, language='python')

        # Download button
        st.download_button(
            label="📥 Download Python Script",
            data=code,
            file_name=f"autoxgb_{task}_script.py",
            mime="text/x-python"
        )

        if st.button("✖️ Close Code Export"):
            st.session_state.show_code_export = False
            st.rerun()

    # Advanced visualizations
    if task != 'forecasting':
        st.markdown("### 🔍 Model Explainability")

        # Feature importance
        try:
            if hasattr(trainer, 'model') and trainer.model is not None:
                st.markdown("#### 📊 Feature Importance")

                # Get feature importance from XGBoost model
                if hasattr(trainer.model, 'get_booster'):
                    booster = trainer.model.get_booster()
                    importance_dict = booster.get_score(importance_type='gain')

                    if importance_dict:
                        # Create dataframe
                        importance_df = pd.DataFrame([
                            {'Feature': k, 'Importance': v}
                            for k, v in importance_dict.items()
                        ]).sort_values('Importance', ascending=False).head(10)

                        # Display as bar chart
                        st.bar_chart(importance_df.set_index('Feature'))

                        # Download button
                        csv = importance_df.to_csv(index=False)
                        st.download_button(
                            label="📥 Download Feature Importance",
                            data=csv,
                            file_name="feature_importance.csv",
                            mime="text/csv"
                        )
                    else:
                        st.info("Feature importance not available for this model")

        except Exception as e:
            st.warning(f"Feature importance unavailable: {e}")

        # SHAP explanations
        with st.expander("🎯 SHAP Explanations (Advanced)", expanded=False):
            st.info("""
            **SHAP (SHapley Additive exPlanations)** provides detailed insights into:
            - How each feature contributes to predictions
            - Global feature importance
            - Individual prediction explanations

            This feature requires SHAP library installation.
            """)

            if st.button("Generate SHAP Summary"):
                try:
                    import shap

                    with st.spinner("Generating SHAP explanations..."):
                        # Get sample of data
                        X = st.session_state.dataset.drop(columns=[results['target']])
                        sample_size = min(100, len(X))
                        X_sample = X.sample(n=sample_size, random_state=42)

                        # Create explainer
                        explainer = shap.TreeExplainer(trainer.model)
                        shap_values = explainer.shap_values(X_sample)

                        # Summary plot
                        st.markdown("#### SHAP Summary Plot")
                        fig, ax = plt.subplots(figsize=(10, 6))
                        shap.summary_plot(shap_values, X_sample, show=False)
                        st.pyplot(fig)
                        plt.close()

                        st.success("✅ SHAP analysis complete!")

                except ImportError:
                    st.error("❌ SHAP library not installed. Run: `pip install shap`")
                except Exception as e:
                    st.error(f"❌ SHAP analysis failed: {e}")

    # Training history and comparison
    if st.session_state.training_history:
        st.markdown("### 📜 Training History")

        history_df = pd.DataFrame(st.session_state.training_history)
        st.dataframe(history_df, use_container_width=True)

        # Experiment comparison
        if len(st.session_state.training_history) > 1:
            st.markdown("### 🔬 Experiment Comparison")

            # Group by task
            tasks = history_df['task'].unique()

            for task_type in tasks:
                task_history = history_df[history_df['task'] == task_type]

                if len(task_history) > 1:
                    st.markdown(f"**{task_type.title()} Models:**")

                    # Compare metrics
                    if task_type == 'classification' and 'metrics' in task_history.columns:
                        metrics_list = []
                        for idx, row in task_history.iterrows():
                            if 'metrics' in row and isinstance(row['metrics'], dict):
                                metrics_list.append({
                                    'Experiment': f"#{idx + 1}",
                                    'Timestamp': row['timestamp'],
                                    'Target': row['target'],
                                    'Accuracy': row['metrics'].get('accuracy', 0),
                                    'F1 Score': row['metrics'].get('f1_score', 0),
                                    'Precision': row['metrics'].get('precision', 0),
                                    'Recall': row['metrics'].get('recall', 0)
                                })

                        if metrics_list:
                            comp_df = pd.DataFrame(metrics_list)
                            st.dataframe(comp_df, use_container_width=True)

                            # Highlight best
                            best_idx = comp_df['Accuracy'].idxmax()
                            st.success(f"🏆 Best model: Experiment #{best_idx + 1} (Accuracy: {comp_df.loc[best_idx, 'Accuracy']:.4f})")

                            # Visualization
                            st.markdown("**Metrics Comparison Chart:**")
                            chart_data = comp_df.set_index('Experiment')[['Accuracy', 'F1 Score', 'Precision', 'Recall']]
                            st.line_chart(chart_data)

                    elif task_type == 'regression' and 'metrics' in task_history.columns:
                        metrics_list = []
                        for idx, row in task_history.iterrows():
                            if 'metrics' in row and isinstance(row['metrics'], dict):
                                metrics_list.append({
                                    'Experiment': f"#{idx + 1}",
                                    'Timestamp': row['timestamp'],
                                    'Target': row['target'],
                                    'RMSE': row['metrics'].get('rmse', 0),
                                    'MAE': row['metrics'].get('mae', 0),
                                    'R² Score': row['metrics'].get('r2_score', 0)
                                })

                        if metrics_list:
                            comp_df = pd.DataFrame(metrics_list)
                            st.dataframe(comp_df, use_container_width=True)

                            # Highlight best
                            best_idx = comp_df['R² Score'].idxmax()
                            st.success(f"🏆 Best model: Experiment #{best_idx + 1} (R² Score: {comp_df.loc[best_idx, 'R² Score']:.4f})")

                            # Visualization
                            st.markdown("**Metrics Comparison Chart:**")
                            chart_data = comp_df.set_index('Experiment')[['RMSE', 'MAE', 'R² Score']]
                            st.line_chart(chart_data)

            # Clear history button
            if st.button("🗑️ Clear Training History"):
                st.session_state.training_history = []
                st.rerun()


def main():
    """Main Studio application."""
    initialize_session_state()
    render_header()
    render_sidebar()

    # Main content area with tabs
    tab1, tab2, tab3 = st.tabs([
        "💬 Chat & Suggestions",
        "📊 Data Explorer",
        "🎯 Training & Results"
    ])

    with tab1:
        col1, col2 = st.columns([2, 1])

        with col1:
            render_chat_panel()

        with col2:
            render_suggestions_panel()

    with tab2:
        render_data_panel()

    with tab3:
        train_col, results_col = st.columns([1, 1])

        with train_col:
            render_training_panel()

        with results_col:
            render_results_panel()

    # Footer
    st.markdown("---")
    st.markdown(
        "**AutoXGBoost Studio** | Stage 6: Human-in-the-Loop ML | "
        "[Documentation](https://github.com/yourusername/autoxgb) | "
        "Built with ❤️ and Claude Code"
    )


if __name__ == "__main__":
    main()
