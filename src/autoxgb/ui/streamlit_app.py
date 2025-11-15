"""Streamlit interactive dashboard for AutoXGBoost.

This module provides a comprehensive web-based UI for:
- Model training with real-time progress
- Dataset diagnostics and visualization
- Model performance analysis
- SHAP-based explainability
- Bias and fairness analysis
- Model card generation

Run with: streamlit run src/autoxgb/ui/streamlit_app.py
"""

import sys
from pathlib import Path
from typing import Optional

import pandas as pd
import streamlit as st

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from autoxgb import AutoXGBTrainer
from autoxgb.reporting.bias_analyzer import BiasAnalyzer
from autoxgb.reporting.dataset_diagnostics import DatasetDiagnostics
from autoxgb.reporting.model_card import ModelCardGenerator

# Configure page
st.set_page_config(
    page_title="AutoXGBoost Dashboard",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)


def main():
    """Main application entry point."""
    st.title("🚀 AutoXGBoost Interactive Dashboard")
    st.markdown("**Stage 2: Explainable Experience**")

    # Sidebar navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.radio(
        "Select Page",
        [
            "Home",
            "Dataset Diagnostics",
            "Train Model",
            "Model Analysis",
            "Explainability",
            "Bias & Fairness",
            "Model Card",
        ],
    )

    # Initialize session state
    if "data" not in st.session_state:
        st.session_state.data = None
    if "trainer" not in st.session_state:
        st.session_state.trainer = None
    if "target_column" not in st.session_state:
        st.session_state.target_column = None

    # Route to appropriate page
    if page == "Home":
        show_home_page()
    elif page == "Dataset Diagnostics":
        show_dataset_diagnostics_page()
    elif page == "Train Model":
        show_train_model_page()
    elif page == "Model Analysis":
        show_model_analysis_page()
    elif page == "Explainability":
        show_explainability_page()
    elif page == "Bias & Fairness":
        show_bias_fairness_page()
    elif page == "Model Card":
        show_model_card_page()


def show_home_page():
    """Display home page."""
    st.header("Welcome to AutoXGBoost Dashboard")

    st.markdown("""
    This interactive dashboard provides a complete workflow for automated machine learning:

    ### 📊 Dataset Diagnostics
    - Upload and analyze your data
    - View data quality metrics
    - Identify missing values and outliers
    - Explore feature distributions

    ### 🎯 Train Model
    - Configure training parameters
    - Train models with automatic hyperparameter optimization
    - Monitor training progress
    - View performance metrics

    ### 📈 Model Analysis
    - Evaluate model performance
    - View detailed metrics
    - Compare predictions vs actuals

    ### 🔍 Explainability
    - SHAP-based feature importance
    - Interactive visualizations
    - Understand model decisions

    ### ⚖️ Bias & Fairness
    - Analyze model fairness across groups
    - Calculate demographic parity
    - Generate fairness reports

    ### 📄 Model Card
    - Auto-generate comprehensive model documentation
    - Export model cards for governance
    - Document intended use and limitations

    ---

    ### Getting Started
    1. Use the **Dataset Diagnostics** page to upload and analyze your data
    2. Navigate to **Train Model** to train your XGBoost model
    3. Explore **Model Analysis** and **Explainability** to understand your model
    4. Review **Bias & Fairness** to ensure responsible AI
    5. Generate a **Model Card** for documentation
    """)

    # Data upload section
    st.subheader("Quick Start: Upload Data")
    uploaded_file = st.file_uploader(
        "Upload CSV or Parquet file",
        type=["csv", "parquet", "pq"],
        help="Upload your dataset to get started",
    )

    if uploaded_file is not None:
        try:
            if uploaded_file.name.endswith(".csv"):
                data = pd.read_csv(uploaded_file)
            else:
                data = pd.read_parquet(uploaded_file)

            st.session_state.data = data
            st.success(f"✅ Data loaded successfully! Shape: {data.shape}")

            # Show preview
            st.subheader("Data Preview")
            st.dataframe(data.head(10))

            st.info("👈 Navigate to **Dataset Diagnostics** to analyze your data")

        except Exception as e:
            st.error(f"Error loading data: {str(e)}")


def show_dataset_diagnostics_page():
    """Display dataset diagnostics page."""
    st.header("📊 Dataset Diagnostics")

    if st.session_state.data is None:
        st.warning("⚠️ Please upload data first from the Home page")
        return

    data = st.session_state.data

    # Basic info
    st.subheader("Basic Information")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Rows", f"{len(data):,}")
    with col2:
        st.metric("Columns", len(data.columns))
    with col3:
        st.metric("Memory", f"{data.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
    with col4:
        st.metric("Duplicates", f"{data.duplicated().sum():,}")

    # Run diagnostics
    with st.spinner("Running diagnostics..."):
        diagnostics = DatasetDiagnostics(data)
        results = diagnostics.analyze()

    # Data Quality Score
    st.subheader("Data Quality Score")
    quality = results["data_quality_score"]

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Overall Score", f"{quality['overall']:.1f}/100", help=quality['rating'])
    with col2:
        st.metric("Completeness", f"{quality['completeness']:.1f}/100")
    with col3:
        st.metric("Uniqueness", f"{quality['uniqueness']:.1f}/100")
    with col4:
        st.metric("Consistency", f"{quality['consistency']:.1f}/100")

    # Missing Values
    st.subheader("Missing Values Analysis")
    missing = results["missing_values"]

    if missing["missing_by_column"]:
        missing_df = pd.DataFrame(missing["missing_by_column"])
        st.dataframe(missing_df)
    else:
        st.success("✅ No missing values found!")

    # Data Types
    st.subheader("Feature Types")
    types = results["data_types"]

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Numerical", types['n_numerical'])
    with col2:
        st.metric("Categorical", types['n_categorical'])
    with col3:
        st.metric("Datetime", types['n_datetime'])

    # Numerical features
    if results.get("numerical_stats"):
        st.subheader("Numerical Features")
        with st.expander("View Statistics"):
            num_df = pd.DataFrame(results["numerical_stats"]["features"])
            st.dataframe(num_df)

    # Categorical features
    if results.get("categorical_stats"):
        st.subheader("Categorical Features")
        with st.expander("View Statistics"):
            cat_df = pd.DataFrame(results["categorical_stats"]["features"])
            st.dataframe(cat_df)

    # Outliers
    if results.get("outliers") and results["outliers"].get("features"):
        st.subheader("Outlier Detection")
        outlier_df = pd.DataFrame(results["outliers"]["features"])
        outlier_df = outlier_df[outlier_df["outliers_iqr"] > 0]
        if len(outlier_df) > 0:
            st.dataframe(outlier_df)
        else:
            st.success("✅ No significant outliers detected!")

    # Download report
    st.subheader("Export Report")
    if st.button("Generate Full Report"):
        report = diagnostics.generate_report()
        st.download_button(
            label="Download Diagnostics Report",
            data=report,
            file_name="dataset_diagnostics.md",
            mime="text/markdown",
        )


def show_train_model_page():
    """Display model training page."""
    st.header("🎯 Train Model")

    if st.session_state.data is None:
        st.warning("⚠️ Please upload data first from the Home page")
        return

    data = st.session_state.data

    # Target selection
    st.subheader("1. Select Target Column")
    target_column = st.selectbox(
        "Target Column",
        options=data.columns.tolist(),
        index=len(data.columns) - 1,
        help="Select the column to predict",
    )
    st.session_state.target_column = target_column

    # Training configuration
    st.subheader("2. Configure Training")

    col1, col2 = st.columns(2)
    with col1:
        task = st.selectbox(
            "Task Type",
            ["auto", "classification", "regression"],
            help="Select task type or use 'auto' for automatic detection",
        )
        n_trials = st.slider(
            "Optimization Trials",
            min_value=10,
            max_value=200,
            value=50,
            step=10,
            help="More trials = better optimization but slower training",
        )

    with col2:
        test_size = st.slider(
            "Test Size",
            min_value=0.1,
            max_value=0.4,
            value=0.2,
            step=0.05,
            help="Proportion of data to use for validation",
        )
        random_seed = st.number_input(
            "Random Seed",
            min_value=1,
            max_value=9999,
            value=42,
            help="Set random seed for reproducibility",
        )

    # Train button
    st.subheader("3. Train Model")

    if st.button("🚀 Start Training", type="primary"):
        try:
            X = data.drop(columns=[target_column])
            y = data[target_column]

            # Progress indicators
            progress_bar = st.progress(0)
            status_text = st.empty()

            status_text.text("Initializing trainer...")
            progress_bar.progress(10)

            trainer = AutoXGBTrainer(
                task=task,
                n_trials=n_trials,
                random_seed=random_seed,
            )

            status_text.text(f"Training with {n_trials} optimization trials...")
            progress_bar.progress(30)

            trainer.fit(X, y, test_size=test_size)

            progress_bar.progress(100)
            status_text.text("Training complete!")

            st.session_state.trainer = trainer

            st.success("✅ Model trained successfully!")

            # Display metrics
            st.subheader("Training Results")

            if trainer.training_metrics:
                metrics_df = pd.DataFrame([trainer.training_metrics])
                st.dataframe(metrics_df)

            # Display best parameters
            if trainer.best_params:
                st.subheader("Best Hyperparameters")
                with st.expander("View Parameters"):
                    st.json(trainer.best_params)

            st.info("👈 Navigate to **Model Analysis** to explore your model's performance")

        except Exception as e:
            st.error(f"Error during training: {str(e)}")
            import traceback
            st.code(traceback.format_exc())


def show_model_analysis_page():
    """Display model analysis page."""
    st.header("📈 Model Analysis")

    if st.session_state.trainer is None:
        st.warning("⚠️ Please train a model first from the Train Model page")
        return

    trainer = st.session_state.trainer
    data = st.session_state.data
    target_column = st.session_state.target_column

    # Performance metrics
    st.subheader("Performance Metrics")

    if trainer.training_metrics:
        # Display as cards
        metrics = trainer.training_metrics
        n_metrics = len(metrics)
        cols = st.columns(min(n_metrics, 4))

        for i, (metric_name, metric_value) in enumerate(metrics.items()):
            with cols[i % 4]:
                if isinstance(metric_value, (int, float)):
                    st.metric(metric_name.replace("_", " ").title(), f"{metric_value:.4f}")
                else:
                    st.metric(metric_name.replace("_", " ").title(), str(metric_value))

    # Feature importance
    st.subheader("Feature Importance")

    if hasattr(trainer.model, "feature_importances_"):
        importance_df = pd.DataFrame({
            "Feature": trainer.feature_names,
            "Importance": trainer.model.feature_importances_,
        }).sort_values("Importance", ascending=False)

        st.bar_chart(importance_df.set_index("Feature").head(15))

        with st.expander("View All Features"):
            st.dataframe(importance_df)

    # Model info
    st.subheader("Model Information")

    col1, col2 = st.columns(2)
    with col1:
        st.write(f"**Task Type:** {trainer.task}")
        st.write(f"**Number of Features:** {len(trainer.feature_names)}")

    with col2:
        if trainer.best_params:
            st.write(f"**Max Depth:** {trainer.best_params.get('max_depth', 'N/A')}")
            st.write(f"**Learning Rate:** {trainer.best_params.get('learning_rate', 'N/A'):.4f}")

    # Save model
    st.subheader("Save Model")

    model_name = st.text_input("Model Filename", value="autoxgb_model.pkl")

    if st.button("💾 Save Model"):
        try:
            trainer.save(model_name)
            st.success(f"✅ Model saved to {model_name}")
        except Exception as e:
            st.error(f"Error saving model: {str(e)}")


def show_explainability_page():
    """Display SHAP explainability page."""
    st.header("🔍 Explainability (SHAP Analysis)")

    if st.session_state.trainer is None:
        st.warning("⚠️ Please train a model first from the Train Model page")
        return

    st.info("ℹ️ SHAP analysis requires the shap package. Full integration coming soon!")

    st.markdown("""
    ### SHAP (SHapley Additive exPlanations)

    SHAP values help explain individual predictions by showing:
    - Which features contributed most to a prediction
    - How each feature influenced the prediction (positive or negative)
    - Feature importance across all predictions

    **Available in AutoXGBoost CLI:**
    ```bash
    autoxgb explain model.pkl data.csv --output ./shap_reports
    ```

    This will generate:
    - Summary plots
    - Waterfall charts
    - Feature importance rankings
    - Comprehensive SHAP reports
    """)


def show_bias_fairness_page():
    """Display bias and fairness analysis page."""
    st.header("⚖️ Bias & Fairness Analysis")

    if st.session_state.trainer is None:
        st.warning("⚠️ Please train a model first from the Train Model page")
        return

    data = st.session_state.data
    trainer = st.session_state.trainer
    target_column = st.session_state.target_column

    st.subheader("1. Select Sensitive Attributes")

    # Get available columns (exclude target)
    available_columns = [col for col in data.columns if col != target_column]

    sensitive_attrs = st.multiselect(
        "Sensitive Attributes",
        options=available_columns,
        help="Select demographic or sensitive attributes to analyze for bias (e.g., gender, age_group, race)",
    )

    if not sensitive_attrs:
        st.info("Please select at least one sensitive attribute to analyze")
        return

    # Run bias analysis
    st.subheader("2. Bias Analysis Results")

    if st.button("🔍 Analyze Bias", type="primary"):
        try:
            X = data.drop(columns=[target_column])
            y = data[target_column]

            # Get predictions
            predictions = trainer.predict(X)

            # Run bias analysis
            analyzer = BiasAnalyzer(
                predictions=predictions,
                true_labels=y.values,
                sensitive_features=data[sensitive_attrs],
                task_type=trainer.task,
            )

            with st.spinner("Analyzing bias..."):
                results = analyzer.analyze()

            # Display results for each attribute
            for attr, attr_results in results.items():
                st.subheader(f"Analysis: {attr}")

                # Summary
                st.info(attr_results["summary"])

                # Fairness score
                fairness_score = attr_results["fairness_metrics"]["overall_fairness_score"]

                col1, col2 = st.columns([1, 3])
                with col1:
                    st.metric("Fairness Score", f"{fairness_score:.1f}/100")

                with col2:
                    # Performance by group
                    group_metrics_list = []
                    for group, metrics in attr_results["group_metrics"].items():
                        metrics_copy = metrics.copy()
                        metrics_copy["group"] = group
                        group_metrics_list.append(metrics_copy)

                    if group_metrics_list:
                        group_df = pd.DataFrame(group_metrics_list)
                        st.dataframe(group_df)

                # Fairness metrics
                with st.expander("View Fairness Metrics"):
                    st.json(attr_results["fairness_metrics"])

            # Generate report
            st.subheader("3. Export Report")

            if st.button("Generate Bias Report"):
                report = analyzer.generate_report()
                st.download_button(
                    label="Download Bias Report",
                    data=report,
                    file_name="bias_fairness_report.md",
                    mime="text/markdown",
                )

        except Exception as e:
            st.error(f"Error during bias analysis: {str(e)}")
            import traceback
            st.code(traceback.format_exc())


def show_model_card_page():
    """Display model card generation page."""
    st.header("📄 Model Card Generator")

    if st.session_state.trainer is None:
        st.warning("⚠️ Please train a model first from the Train Model page")
        return

    trainer = st.session_state.trainer
    data = st.session_state.data
    target_column = st.session_state.target_column

    st.subheader("1. Model Information")

    col1, col2 = st.columns(2)
    with col1:
        model_name = st.text_input("Model Name", value="My XGBoost Model")
        model_version = st.text_input("Version", value="1.0.0")

    with col2:
        model_type = st.text_input("Model Type", value="XGBoost Classifier/Regressor")

    st.subheader("2. Intended Use")

    use_cases = st.text_area(
        "Intended Use Cases (one per line)",
        value="Prediction task on tabular data\nDecision support for business analytics",
        height=100,
    )

    st.subheader("3. Limitations")

    limitations = st.text_area(
        "Known Limitations (one per line)",
        value="May not generalize to data distributions significantly different from training data\nRequires similar preprocessing for new data",
        height=100,
    )

    # Generate model card
    st.subheader("4. Generate Model Card")

    if st.button("📝 Generate Model Card", type="primary"):
        try:
            generator = ModelCardGenerator(
                model_name=model_name,
                model_version=model_version,
                model_type=model_type,
                task_type=trainer.task,
            )

            # Add training details
            X = data.drop(columns=[target_column])
            generator.add_training_details(
                n_samples=len(data),
                n_features=len(X.columns),
                validation_strategy="train_test_split",
                test_size=0.2,
            )

            # Add performance metrics
            if trainer.training_metrics:
                generator.add_performance_metrics(trainer.training_metrics, dataset="validation")

            # Add feature info
            if hasattr(trainer.model, "feature_importances_"):
                importance_dict = dict(zip(trainer.feature_names, trainer.model.feature_importances_))
                generator.add_feature_info(
                    feature_names=trainer.feature_names,
                    feature_importance=importance_dict,
                )

            # Add use cases and limitations
            use_case_list = [line.strip() for line in use_cases.split("\n") if line.strip()]
            generator.add_intended_use(use_case_list)

            limitations_list = [line.strip() for line in limitations.split("\n") if line.strip()]
            generator.add_limitations(limitations_list)

            # Add hyperparameters
            if trainer.best_params:
                generator.add_hyperparameters(trainer.best_params)

            # Generate card
            model_card = generator.generate()

            st.subheader("Model Card Preview")
            st.markdown(model_card)

            # Download button
            st.download_button(
                label="Download Model Card",
                data=model_card,
                file_name=f"{model_name.replace(' ', '_')}_model_card.md",
                mime="text/markdown",
            )

            st.success("✅ Model card generated successfully!")

        except Exception as e:
            st.error(f"Error generating model card: {str(e)}")
            import traceback
            st.code(traceback.format_exc())


if __name__ == "__main__":
    main()
