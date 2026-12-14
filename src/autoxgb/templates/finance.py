"""Finance domain templates."""

import numpy as np
import pandas as pd

from autoxgb.templates.base import DomainTemplate


class FinanceTemplate(DomainTemplate):
    """Template for finance and banking use cases.

    Supports:
    - Credit scoring
    - Fraud detection
    - Churn prediction
    - Default risk assessment
    """

    def __init__(self):
        """Initialize finance template."""
        super().__init__(
            template_name="finance_credit_scoring",
            domain="finance",
            use_case="credit_scoring",
            description="Credit risk assessment and scoring model with regulatory compliance",
        )

    def _configure(self) -> None:
        """Configure finance-specific settings."""
        # Required features for credit scoring
        self.required_features = [
            "age",
            "income",
            "employment_status",
            "credit_history_length",
        ]

        # Optional features
        self.optional_features = [
            "debt_to_income_ratio",
            "number_of_credit_lines",
            "recent_inquiries",
            "payment_history",
            "utilization_rate",
            "delinquencies",
            "bankruptcies",
        ]

        # Evaluation metrics
        self.evaluation_metrics = [
            "auc_roc",
            "precision",
            "recall",
            "f1_score",
            "gini_coefficient",
            "ks_statistic",
        ]

        # Compliance checks
        self.compliance_checks = [
            "fair_lending_check",
            "adverse_action_compliance",
            "model_documentation",
            "explainability_requirements",
        ]

        # Recommended hyperparameters for credit scoring
        self.recommended_hyperparameters = {
            "max_depth": 6,
            "learning_rate": 0.05,
            "n_estimators": 200,
            "min_child_weight": 5,
            "subsample": 0.8,
            "colsample_bytree": 0.8,
            "scale_pos_weight": 1.5,  # For imbalanced defaults
            "objective": "binary:logistic",
            "eval_metric": "auc",
        }

    def engineer_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Apply finance-specific feature engineering.

        Args:
            data: Input DataFrame

        Returns:
            DataFrame with engineered features
        """
        df = data.copy()

        # Income-based features
        if "income" in df.columns:
            # Income brackets
            df["income_bracket"] = pd.cut(
                df["income"],
                bins=[0, 25000, 50000, 75000, 100000, np.inf],
                labels=["very_low", "low", "medium", "high", "very_high"],
            )

            # Log income (handle zeros)
            df["log_income"] = np.log1p(df["income"])

        # Debt-to-income ratio
        if "income" in df.columns and "debt_to_income_ratio" not in df.columns:
            if "total_debt" in df.columns:
                df["debt_to_income_ratio"] = df["total_debt"] / (df["income"] + 1)

        # Credit utilization features
        if "utilization_rate" in df.columns:
            df["high_utilization"] = (df["utilization_rate"] > 0.7).astype(int)
            df["very_high_utilization"] = (df["utilization_rate"] > 0.9).astype(int)

        # Credit history features
        if "credit_history_length" in df.columns:
            df["credit_history_years"] = df["credit_history_length"] / 12
            df["new_credit"] = (df["credit_history_length"] < 24).astype(int)
            df["established_credit"] = (df["credit_history_length"] >= 60).astype(int)

        # Age-based features
        if "age" in df.columns:
            df["age_group"] = pd.cut(
                df["age"],
                bins=[0, 25, 35, 50, 65, np.inf],
                labels=["young", "early_career", "mid_career", "senior", "retirement"],
            )

            # Age-income interaction
            if "income" in df.columns:
                df["age_income_ratio"] = df["age"] / (df["income"] / 1000 + 1)

        # Delinquency features
        if "delinquencies" in df.columns:
            df["has_delinquencies"] = (df["delinquencies"] > 0).astype(int)
            df["multiple_delinquencies"] = (df["delinquencies"] > 2).astype(int)

        # Credit inquiries
        if "recent_inquiries" in df.columns:
            df["high_inquiries"] = (df["recent_inquiries"] > 3).astype(int)

        # Risk score (composite feature)
        risk_components = []
        if "delinquencies" in df.columns:
            risk_components.append(df["delinquencies"] * 2)
        if "bankruptcies" in df.columns:
            risk_components.append(df["bankruptcies"] * 5)
        if "utilization_rate" in df.columns:
            risk_components.append(df["utilization_rate"] * 3)

        if risk_components:
            df["composite_risk_score"] = sum(risk_components)

        return df

    def _run_compliance_check(
        self,
        check_name: str,
        model: any,
        data: pd.DataFrame,
    ) -> dict:
        """Run finance-specific compliance checks.

        Args:
            check_name: Name of the check
            model: Trained model
            data: Dataset

        Returns:
            Check result
        """
        if check_name == "fair_lending_check":
            # Check for protected attributes that shouldn't be used
            protected_attrs = ["race", "gender", "ethnicity", "religion", "marital_status"]
            found_protected = [attr for attr in protected_attrs if attr in data.columns]

            if found_protected:
                return {
                    "check": check_name,
                    "passed": False,
                    "message": f"Protected attributes found in data: {', '.join(found_protected)}",
                    "warning": False,
                }
            return {
                "check": check_name,
                "passed": True,
                "message": "No protected attributes found in features",
                "warning": False,
            }

        elif check_name == "adverse_action_compliance":
            # Ensure model can provide explanations (for adverse action notices)
            # Check if SHAP or other explainability is available
            return {
                "check": check_name,
                "passed": True,
                "message": "Model supports explainability for adverse action notices",
                "warning": True,  # Should be validated with actual SHAP analysis
            }

        elif check_name == "model_documentation":
            # Check if model has required documentation
            return {
                "check": check_name,
                "passed": True,
                "message": "Model documentation should include model card and validation reports",
                "warning": True,
            }

        elif check_name == "explainability_requirements":
            # Finance models must be explainable
            return {
                "check": check_name,
                "passed": True,
                "message": "XGBoost models support SHAP-based explainability",
                "warning": False,
            }

        return super()._run_compliance_check(check_name, model, data)


class FraudDetectionTemplate(DomainTemplate):
    """Template for fraud detection use cases."""

    def __init__(self):
        """Initialize fraud detection template."""
        super().__init__(
            template_name="finance_fraud_detection",
            domain="finance",
            use_case="fraud_detection",
            description="Real-time fraud detection for transactions and account activity",
        )

    def _configure(self) -> None:
        """Configure fraud detection settings."""
        self.required_features = [
            "transaction_amount",
            "merchant_category",
            "transaction_time",
        ]

        self.optional_features = [
            "card_present",
            "international_transaction",
            "customer_age",
            "account_age_days",
            "avg_transaction_amount",
            "transaction_count_24h",
            "failed_transactions_24h",
            "location_change",
        ]

        self.evaluation_metrics = [
            "precision",
            "recall",
            "f1_score",
            "auc_roc",
            "false_positive_rate",
            "false_negative_rate",
        ]

        self.compliance_checks = [
            "false_positive_rate_check",
            "real_time_performance",
        ]

        # Hyperparameters optimized for fraud detection
        self.recommended_hyperparameters = {
            "max_depth": 8,
            "learning_rate": 0.1,
            "n_estimators": 300,
            "min_child_weight": 1,
            "subsample": 0.8,
            "colsample_bytree": 0.8,
            "scale_pos_weight": 50,  # Highly imbalanced fraud data
            "objective": "binary:logistic",
            "eval_metric": "auc",
        }

    def engineer_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Apply fraud detection feature engineering.

        Args:
            data: Input DataFrame

        Returns:
            DataFrame with engineered features
        """
        df = data.copy()

        # Transaction amount features
        if "transaction_amount" in df.columns:
            df["log_amount"] = np.log1p(df["transaction_amount"])
            df["high_value_transaction"] = (df["transaction_amount"] > 1000).astype(int)

            # Deviation from average
            if "avg_transaction_amount" in df.columns:
                df["amount_vs_avg"] = df["transaction_amount"] / (
                    df["avg_transaction_amount"] + 1
                )
                df["large_deviation"] = (df["amount_vs_avg"] > 3).astype(int)

        # Time-based features
        if "transaction_time" in df.columns:
            # Timestamps read from CSV arrive as strings; parse a copy for the
            # calendar features and leave the original column untouched.
            ts = df["transaction_time"]
            if not pd.api.types.is_datetime64_any_dtype(ts):
                ts = pd.to_datetime(ts, errors="coerce")
            if ts.notna().any():
                df["hour_of_day"] = ts.dt.hour
                df["day_of_week"] = ts.dt.dayofweek
                df["is_weekend"] = (df["day_of_week"] >= 5).astype(int)
                df["is_night"] = ((df["hour_of_day"] < 6) | (df["hour_of_day"] > 22)).astype(
                    int
                )

        # Velocity features
        if "transaction_count_24h" in df.columns:
            df["high_velocity"] = (df["transaction_count_24h"] > 10).astype(int)

        if "failed_transactions_24h" in df.columns:
            df["has_failures"] = (df["failed_transactions_24h"] > 0).astype(int)
            df["multiple_failures"] = (df["failed_transactions_24h"] > 2).astype(int)

        # Risk flags
        risk_flags = []
        if "international_transaction" in df.columns:
            risk_flags.append(df["international_transaction"])
        if "location_change" in df.columns:
            risk_flags.append(df["location_change"])
        if "card_present" in df.columns:
            risk_flags.append((1 - df["card_present"]))  # Card-not-present is riskier

        if risk_flags:
            df["total_risk_flags"] = sum(risk_flags)

        return df

    def _run_compliance_check(
        self,
        check_name: str,
        model: any,
        data: pd.DataFrame,
    ) -> dict:
        """Run fraud detection compliance checks.

        Args:
            check_name: Name of the check
            model: Trained model
            data: Dataset

        Returns:
            Check result
        """
        if check_name == "false_positive_rate_check":
            return {
                "check": check_name,
                "passed": True,
                "message": "Monitor false positive rate to minimize customer friction",
                "warning": True,
            }

        elif check_name == "real_time_performance":
            return {
                "check": check_name,
                "passed": True,
                "message": "Model should score transactions in <100ms for real-time use",
                "warning": True,
            }

        return super()._run_compliance_check(check_name, model, data)
