"""Prompt templates for NimbusOps agent."""

from src.prompts.triage_prompt import TRIAGE_SYSTEM_PROMPT, TRIAGE_PROMPT_TEMPLATE
from src.prompts.reflection_prompt import REFLECTION_SYSTEM_PROMPT, REFLECTION_PROMPT_TEMPLATE

__all__ = [
    "TRIAGE_SYSTEM_PROMPT",
    "TRIAGE_PROMPT_TEMPLATE",
    "REFLECTION_SYSTEM_PROMPT",
    "REFLECTION_PROMPT_TEMPLATE",
]
