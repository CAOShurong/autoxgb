"""Unit tests for TemplateRegistry."""

import numpy as np
import pandas as pd
import pytest

from autoxgb.templates import get_registry
from autoxgb.templates.base import DomainTemplate


def test_registry_initialization():
    """Test registry initialization and auto-registration."""
    registry = get_registry()

    templates = registry.list_templates()
    assert len(templates) > 0
    assert "finance_credit_scoring" in templates
    assert "finance_fraud_detection" in templates
    assert "retail_customer_churn" in templates
    assert "healthcare_risk_stratification" in templates


def test_get_template():
    """Test retrieving a template by name."""
    registry = get_registry()

    template = registry.get_template("finance_credit_scoring")
    assert template is not None
    assert template.domain == "finance"
    assert template.use_case == "credit_scoring"


def test_get_template_not_found():
    """Test error when template not found."""
    registry = get_registry()

    with pytest.raises(ValueError, match="Template .* not found"):
        registry.get_template("nonexistent_template")


def test_get_templates_by_domain():
    """Test filtering templates by domain."""
    registry = get_registry()

    finance_templates = registry.get_templates_by_domain("finance")
    assert len(finance_templates) >= 2  # At least credit scoring and fraud detection

    for template in finance_templates:
        assert template.domain.lower() == "finance"


def test_get_templates_by_use_case():
    """Test filtering templates by use case."""
    registry = get_registry()

    # Get all templates first to see what's available
    all_templates = [registry.get_template(name) for name in registry.list_templates()]

    # Try a known use case
    credit_templates = registry.get_templates_by_use_case("credit_scoring")
    assert len(credit_templates) >= 1

    for template in credit_templates:
        assert template.use_case.lower() == "credit_scoring"


def test_get_template_info():
    """Test getting template information as DataFrame."""
    registry = get_registry()

    # All templates
    info_all = registry.get_template_info()
    assert isinstance(info_all, pd.DataFrame)
    assert len(info_all) > 0
    assert "template_name" in info_all.columns
    assert "domain" in info_all.columns

    # Specific template
    info_single = registry.get_template_info("finance_credit_scoring")
    assert len(info_single) == 1
    assert info_single["template_name"].iloc[0] == "finance_credit_scoring"


def test_recommend_template():
    """Test template recommendation based on data."""
    registry = get_registry()

    # Create sample data matching finance template
    data = pd.DataFrame(
        {
            "age": [25, 30, 45],
            "income": [50000, 75000, 100000],
            "employment_status": ["employed", "employed", "self_employed"],
            "credit_history_length": [24, 60, 120],
        }
    )

    recommendations = registry.recommend_template(data, domain="finance")

    assert len(recommendations) > 0
    assert all("template_name" in rec for rec in recommendations)
    assert all("match_score" in rec for rec in recommendations)

    # Recommendations should be sorted by match score
    scores = [rec["match_score"] for rec in recommendations]
    assert scores == sorted(scores, reverse=True)


def test_generate_catalog():
    """Test catalog generation."""
    registry = get_registry()

    catalog = registry.generate_catalog()

    assert isinstance(catalog, str)
    assert "Domain Template Catalog" in catalog
    assert "Finance" in catalog or "finance" in catalog
    assert "Retail" in catalog or "retail" in catalog


def test_template_validation():
    """Test data validation against template requirements."""
    registry = get_registry()
    template = registry.get_template("finance_credit_scoring")

    # Valid data
    valid_data = pd.DataFrame(
        {
            "age": [25, 30, 45],
            "income": [50000, 75000, 100000],
            "employment_status": ["employed", "employed", "self_employed"],
            "credit_history_length": [24, 60, 120],
        }
    )

    validation = template.validate_data(valid_data)
    assert validation["valid"] is True
    assert len(validation["missing_required"]) == 0

    # Invalid data (missing required features)
    invalid_data = pd.DataFrame(
        {
            "age": [25, 30, 45],
            "income": [50000, 75000, 100000],
        }
    )

    validation = template.validate_data(invalid_data)
    assert validation["valid"] is False
    assert len(validation["missing_required"]) > 0
