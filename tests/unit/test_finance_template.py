"""Unit tests for Finance templates."""

import numpy as np
import pandas as pd
import pytest

from autoxgb.templates.finance import FinanceTemplate, FraudDetectionTemplate


@pytest.fixture
def sample_credit_data():
    """Create sample credit scoring dataset."""
    np.random.seed(42)

    return pd.DataFrame(
        {
            "age": np.random.randint(20, 70, 100),
            "income": np.random.randint(20000, 150000, 100),
            "employment_status": np.random.choice(["employed", "self_employed", "unemployed"], 100),
            "credit_history_length": np.random.randint(6, 240, 100),
            "debt_to_income_ratio": np.random.uniform(0.1, 0.6, 100),
            "utilization_rate": np.random.uniform(0.0, 1.0, 100),
            "delinquencies": np.random.randint(0, 5, 100),
        }
    )


@pytest.fixture
def sample_fraud_data():
    """Create sample fraud detection dataset."""
    np.random.seed(42)

    return pd.DataFrame(
        {
            "transaction_amount": np.random.uniform(10, 5000, 100),
            "merchant_category": np.random.choice(["retail", "food", "travel", "online"], 100),
            "transaction_time": pd.date_range("2024-01-01", periods=100, freq="1h"),
            "card_present": np.random.choice([0, 1], 100),
            "international_transaction": np.random.choice([0, 1], 100, p=[0.9, 0.1]),
            "avg_transaction_amount": np.random.uniform(50, 500, 100),
        }
    )


def test_finance_template_initialization():
    """Test finance template initialization."""
    template = FinanceTemplate()

    assert template.template_name == "finance_credit_scoring"
    assert template.domain == "finance"
    assert template.use_case == "credit_scoring"
    assert len(template.required_features) > 0
    assert len(template.evaluation_metrics) > 0
    assert len(template.compliance_checks) > 0


def test_finance_feature_engineering(sample_credit_data):
    """Test feature engineering for credit scoring."""
    template = FinanceTemplate()

    engineered = template.engineer_features(sample_credit_data)

    # Check new features created
    assert "income_bracket" in engineered.columns
    assert "log_income" in engineered.columns
    assert "credit_history_years" in engineered.columns
    assert "high_utilization" in engineered.columns
    assert "has_delinquencies" in engineered.columns

    # Check feature values are sensible
    assert engineered["log_income"].min() >= 0
    assert engineered["credit_history_years"].min() >= 0
    assert engineered["high_utilization"].isin([0, 1]).all()


def test_finance_data_validation(sample_credit_data):
    """Test data validation for finance template."""
    template = FinanceTemplate()

    # Valid data
    validation = template.validate_data(sample_credit_data)
    assert validation["valid"] is True
    assert len(validation["missing_required"]) == 0

    # Invalid data
    invalid_data = sample_credit_data.drop(columns=["age"])
    validation = template.validate_data(invalid_data)
    assert validation["valid"] is False
    assert "age" in validation["missing_required"]


def test_finance_hyperparameters():
    """Test recommended hyperparameters."""
    template = FinanceTemplate()

    params = template.get_hyperparameters()

    assert "max_depth" in params
    assert "learning_rate" in params
    assert "n_estimators" in params
    assert params["objective"] == "binary:logistic"
    assert params["scale_pos_weight"] > 1  # For imbalanced data


def test_finance_compliance_checks(sample_credit_data):
    """Test compliance checks for finance."""
    template = FinanceTemplate()

    # Check with protected attributes (should fail)
    protected_data = sample_credit_data.copy()
    protected_data["race"] = "unknown"

    results = template.check_compliance(None, protected_data)

    assert results["compliant"] is False
    assert len(results["violations"]) > 0

    # Check without protected attributes (should pass)
    results_valid = template.check_compliance(None, sample_credit_data)

    # Fair lending check should pass
    fair_lending = [c for c in results_valid["checks"] if c["check"] == "fair_lending_check"]
    assert len(fair_lending) > 0
    assert fair_lending[0]["passed"] is True


def test_fraud_detection_template_initialization():
    """Test fraud detection template initialization."""
    template = FraudDetectionTemplate()

    assert template.template_name == "finance_fraud_detection"
    assert template.domain == "finance"
    assert template.use_case == "fraud_detection"
    assert "transaction_amount" in template.required_features


def test_fraud_detection_feature_engineering(sample_fraud_data):
    """Test feature engineering for fraud detection."""
    template = FraudDetectionTemplate()

    engineered = template.engineer_features(sample_fraud_data)

    # Check new features
    assert "log_amount" in engineered.columns
    assert "high_value_transaction" in engineered.columns
    assert "hour_of_day" in engineered.columns
    assert "is_weekend" in engineered.columns
    assert "is_night" in engineered.columns

    # Check time features
    assert engineered["hour_of_day"].min() >= 0
    assert engineered["hour_of_day"].max() < 24
    assert engineered["is_weekend"].isin([0, 1]).all()


def test_fraud_detection_hyperparameters():
    """Test fraud detection hyperparameters."""
    template = FraudDetectionTemplate()

    params = template.get_hyperparameters()

    # Fraud detection should have high scale_pos_weight (highly imbalanced)
    assert params["scale_pos_weight"] > 10
    assert params["max_depth"] > 5  # More complex patterns


def test_template_report_generation():
    """Test template report generation."""
    template = FinanceTemplate()

    report = template.generate_report()

    assert isinstance(report, str)
    assert template.template_name in report
    assert "Required Features" in report
    assert "Compliance Checks" in report


def test_fraud_template_parses_string_timestamps():
    """CSV input gives transaction_time as strings; time features must still be built."""
    df = pd.DataFrame(
        {
            "transaction_time": ["2026-01-05 23:30:00", "2026-01-10 12:00:00"],
            "transaction_amount": [120.0, 15.5],
            "merchant_category": ["online", "grocery"],
        }
    )
    out = FraudDetectionTemplate().engineer_features(df)
    assert out["hour_of_day"].tolist() == [23, 12]
    assert out["is_night"].tolist() == [1, 0]
    assert out["is_weekend"].tolist() == [0, 1]
    # The original column is left as it was.
    assert out["transaction_time"].tolist() == df["transaction_time"].tolist()
