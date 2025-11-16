"""Interactive UI components for AutoXGBoost.

This module provides Streamlit-based interactive dashboards for
model training, analysis, and explainability.

Stage 6: Human-in-the-Loop Studio
- ConversationalAssistant: Natural language interface for ML tasks
- SuggestionsEngine: Intelligent dataset analysis and recommendations
"""

from autoxgb.ui.conversational import ConversationalAssistant, Intent
from autoxgb.ui.suggestions import (
    Priority,
    Suggestion,
    SuggestionsEngine,
    SuggestionType,
)

__all__ = [
    "ConversationalAssistant",
    "Intent",
    "SuggestionsEngine",
    "Suggestion",
    "SuggestionType",
    "Priority",
]
