"""Configuration management using Pydantic."""

from pathlib import Path
from typing import Any, Dict, Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Config(BaseSettings):
    """
    Application configuration with validation.

    Can be loaded from:
    - Environment variables (prefixed with AUTOXGB_)
    - .env files
    - Direct instantiation
    """

    model_config = SettingsConfigDict(
        env_prefix="AUTOXGB_",
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # General settings
    random_seed: int = Field(default=42, description="Global random seed")
    n_jobs: int = Field(default=-1, description="Number of parallel jobs (-1 for all cores)")
    verbose: bool = Field(default=True, description="Enable verbose output")

    # Training settings
    default_n_trials: int = Field(default=100, description="Default Optuna trials")
    default_test_size: float = Field(default=0.2, description="Default test set size")
    early_stopping_rounds: int = Field(default=50, description="Early stopping rounds")

    # Output settings
    output_dir: Path = Field(default=Path("./autoxgb_output"), description="Default output directory")
    save_predictions: bool = Field(default=True, description="Save predictions to file")
    save_shap: bool = Field(default=True, description="Save SHAP analysis")

    # Advanced settings
    optuna_storage: Optional[str] = Field(default=None, description="Optuna storage URL")
    mlflow_tracking_uri: Optional[str] = Field(default=None, description="MLflow tracking URI")
    enable_mlflow: bool = Field(default=False, description="Enable MLflow logging")

    def __init__(self, **kwargs: Any) -> None:
        """Initialize configuration with optional overrides."""
        super().__init__(**kwargs)

    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary."""
        return self.model_dump()

    @classmethod
    def from_dict(cls, config_dict: Dict[str, Any]) -> "Config":
        """Create configuration from dictionary."""
        return cls(**config_dict)

    @classmethod
    def from_file(cls, config_path: Path) -> "Config":
        """Load configuration from YAML or JSON file."""
        # TODO: Implement file loading
        raise NotImplementedError("File loading coming in next iteration")
