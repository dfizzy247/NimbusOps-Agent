"""User preferences schema for memory storage."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class TriageRules(BaseModel):
    """Rules for automatic triage decisions."""
    
    ignore_senders: list[str] = Field(
        default_factory=list,
        description="Email addresses to automatically ignore"
    )
    urgent_keywords: list[str] = Field(
        default_factory=list,
        description="Keywords that indicate urgent messages (e.g., P0, outage, critical)"
    )
    auto_respond_senders: list[str] = Field(
        default_factory=list,
        description="Senders that should always get a response"
    )


class ResponseTone(BaseModel):
    """Preferences for email response tone."""
    
    default: Literal["professional", "friendly", "urgent"] = Field(
        default="professional",
        description="Default tone for email responses"
    )
    overrides: dict[str, str] = Field(
        default_factory=dict,
        description="Sender-specific tone overrides (email -> tone)"
    )


class SchedulingPreferences(BaseModel):
    """Preferences for meeting scheduling."""
    
    default_duration_minutes: int = Field(
        default=30,
        ge=15,
        le=480,
        description="Default meeting duration in minutes"
    )
    preferred_times: list[str] = Field(
        default_factory=lambda: ["14:00-17:00"],
        description="Preferred time ranges for meetings (HH:MM-HH:MM format)"
    )
    buffer_minutes: int = Field(
        default=15,
        ge=0,
        le=60,
        description="Buffer time between meetings"
    )


class UserPreferences(BaseModel):
    """
    Complete user preferences stored in memory.
    
    This schema defines all learnable preferences that influence
    agent behavior across sessions.
    """
    
    triage_rules: TriageRules = Field(
        default_factory=TriageRules,
        description="Rules for automatic triage decisions"
    )
    response_tone: ResponseTone = Field(
        default_factory=ResponseTone,
        description="Preferences for email response tone"
    )
    scheduling: SchedulingPreferences = Field(
        default_factory=SchedulingPreferences,
        description="Preferences for meeting scheduling"
    )
    last_updated: datetime | None = Field(
        default=None,
        description="Timestamp of last preference update"
    )
    
    def to_dict(self) -> dict:
        """Convert to dictionary for storage."""
        return self.model_dump(mode="json")
    
    @classmethod
    def from_dict(cls, data: dict) -> "UserPreferences":
        """Create from dictionary (from storage)."""
        return cls.model_validate(data)
