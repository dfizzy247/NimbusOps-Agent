"""Triage decision schema for structured LLM output."""

from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


class TriageCategory(str, Enum):
    """Enumeration of triage categories."""
    
    IGNORE = "ignore"
    NOTIFY = "notify"
    RESPOND = "respond"
    SCHEDULE_MEETING = "schedule_meeting"
    CLARIFY = "clarify"


class TriageDecision(BaseModel):
    """
    Structured output for triage classification.
    
    This schema ensures consistent, typed responses from the LLM
    for message classification decisions.
    """
    
    decision: Literal["ignore", "notify", "respond", "schedule_meeting", "clarify"] = Field(
        description="The triage decision for the incoming message"
    )
    reasoning: str = Field(
        description="Brief explanation for the triage decision (1-2 sentences)"
    )
    clarification_question: str | None = Field(
        default=None,
        description="If decision is 'clarify', the specific question to ask the user"
    )
    confidence: float = Field(
        default=1.0,
        ge=0.0,
        le=1.0,
        description="Confidence score for the decision (0.0 to 1.0)"
    )
    
    class Config:
        json_schema_extra = {
            "examples": [
                {
                    "decision": "respond",
                    "reasoning": "The sender is asking for the Q3 report, which requires an email response.",
                    "clarification_question": None,
                    "confidence": 0.95
                },
                {
                    "decision": "clarify",
                    "reasoning": "The message mentions 'that thing' without specifying what it refers to.",
                    "clarification_question": "What specific item or topic are you referring to?",
                    "confidence": 0.7
                }
            ]
        }
