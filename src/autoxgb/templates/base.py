"""Base class for domain-specific templates."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Union

import pandas as pd


class DomainTemplate(ABC):
    """Base class for domain-specific ML templates.

    Templates provide:
    - Feature engineering pipelines
    - Domain-specific metrics
    - Compliance checks
    - Recommended hyperparameters
    """

    def __init__(
        self,
        template_name: str,
        domain: str,
        use_case: str,
        description: str,
    ):
        """Initialize domain template.

        Args:
            template_name: Unique template identifier
            domain: Industry domain (e.g., 'finance', 'retail')
            use_case: Specific use case (e.g., 'credit_scoring')
            description: Template description
        """
        self.template_name = template_name
        self.domain = domain
        self.use_case = use_case
        self.description = description

        # Template configuration
        self.feature_engineering_steps: List[Callable] = []
        self.recommended_hyperparameters: Dict[str, Any] = {}
        self.evaluation_metrics: List[str] = []
        self.compliance_checks: List[str] = []
        self.required_features: List[str] = []
        self.optional_features: List[str] = []

        # Initialize template-specific settings
        self._configure()

    @abstractmethod
    def _configure(self) -> None:
        """Configure template-specific settings.

        This method should set:
        - feature_engineering_steps
        - recommended_hyperparameters
        - evaluation_metrics
        - compliance_checks
        - required_features
        - optional_features
        """
        pass

    @abstractmethod
    def engineer_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Apply domain-specific feature engineering.

        Args:
            data: Input DataFrame

        Returns:
            DataFrame with engineered features
        """
        pass

    def validate_data(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Validate that data meets template requirements.

        Args:
            data: Input DataFrame

        Returns:
            Validation results with warnings and errors
        """
        results = {
            "valid": True,
            "errors": [],
            "warnings": [],
            "missing_required": [],
            "missing_optional": [],
        }

        # Check required features
        missing_required = set(self.required_features) - set(data.columns)
        if missing_required:
            results["valid"] = False
            results["errors"].append(
                f"Missing required features: {', '.join(missing_required)}"
            )
            results["missing_required"] = list(missing_required)

        # Check optional features
        missing_optional = set(self.optional_features) - set(data.columns)
        if missing_optional:
            results["warnings"].append(
                f"Missing optional features: {', '.join(missing_optional)}"
            )
            results["missing_optional"] = list(missing_optional)

        return results

    def get_hyperparameters(self) -> Dict[str, Any]:
        """Get recommended hyperparameters for this domain.

        Returns:
            Dictionary of hyperparameter recommendations
        """
        return self.recommended_hyperparameters.copy()

    def get_evaluation_metrics(self) -> List[str]:
        """Get domain-specific evaluation metrics.

        Returns:
            List of metric names
        """
        return self.evaluation_metrics.copy()

    def check_compliance(self, model: Any, data: pd.DataFrame) -> Dict[str, Any]:
        """Run domain-specific compliance checks.

        Args:
            model: Trained model
            data: Dataset

        Returns:
            Compliance check results
        """
        results = {
            "compliant": True,
            "checks": [],
            "violations": [],
            "warnings": [],
        }

        for check in self.compliance_checks:
            check_result = self._run_compliance_check(check, model, data)
            results["checks"].append(check_result)

            if not check_result["passed"]:
                results["compliant"] = False
                results["violations"].append(check_result)
            elif check_result.get("warning"):
                results["warnings"].append(check_result)

        return results

    def _run_compliance_check(
        self,
        check_name: str,
        model: Any,
        data: pd.DataFrame,
    ) -> Dict[str, Any]:
        """Run a specific compliance check.

        Args:
            check_name: Name of the check
            model: Trained model
            data: Dataset

        Returns:
            Check result
        """
        # Base implementation - subclasses should override for specific checks
        return {
            "check": check_name,
            "passed": True,
            "message": f"Check '{check_name}' not implemented",
            "warning": True,
        }

    def get_template_info(self) -> Dict[str, Any]:
        """Get template information.

        Returns:
            Template metadata and configuration
        """
        return {
            "template_name": self.template_name,
            "domain": self.domain,
            "use_case": self.use_case,
            "description": self.description,
            "required_features": self.required_features,
            "optional_features": self.optional_features,
            "evaluation_metrics": self.evaluation_metrics,
            "compliance_checks": self.compliance_checks,
            "hyperparameters": self.recommended_hyperparameters,
        }

    def generate_report(self) -> str:
        """Generate template configuration report.

        Returns:
            Markdown-formatted report
        """
        info = self.get_template_info()

        report = f"""# {info['template_name']} Template

**Domain:** {info['domain']}
**Use Case:** {info['use_case']}
**Description:** {info['description']}

## Required Features
{self._format_list(info['required_features'])}

## Optional Features
{self._format_list(info['optional_features'])}

## Evaluation Metrics
{self._format_list(info['evaluation_metrics'])}

## Compliance Checks
{self._format_list(info['compliance_checks'])}

## Recommended Hyperparameters
{self._format_dict(info['hyperparameters'])}
"""
        return report

    def _format_list(self, items: List[str]) -> str:
        """Format list as markdown."""
        if not items:
            return "- None"
        return "\n".join(f"- {item}" for item in items)

    def _format_dict(self, items: Dict[str, Any]) -> str:
        """Format dictionary as markdown."""
        if not items:
            return "- None"
        return "\n".join(f"- **{key}**: {value}" for key, value in items.items())

    def save_report(self, output_path: Union[str, Path]) -> Path:
        """Save template report to file.

        Args:
            output_path: Path to save report

        Returns:
            Path to saved report
        """
        output_path = Path(output_path)
        report = self.generate_report()
        output_path.write_text(report)
        return output_path
