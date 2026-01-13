"""Unit tests for preference schemas."""

import pytest
from datetime import datetime
from pydantic import ValidationError

from src.schemas.preferences import (
    UserPreferences,
    TriageRules,
    ResponseTone,
    SchedulingPreferences,
)


class TestTriageRules:
    """Tests for TriageRules schema."""
    
    def test_default_values(self):
        """Verify default values are set correctly."""
        rules = TriageRules()
        
        assert rules.ignore_senders == []
        assert rules.urgent_keywords == []
        assert rules.auto_respond_senders == []
    
    def test_with_values(self):
        """Verify values are set correctly."""
        rules = TriageRules(
            ignore_senders=["spam@test.com"],
            urgent_keywords=["P0", "outage"],
            auto_respond_senders=["vip@client.com"]
        )
        
        assert "spam@test.com" in rules.ignore_senders
        assert "P0" in rules.urgent_keywords
        assert "vip@client.com" in rules.auto_respond_senders


class TestResponseTone:
    """Tests for ResponseTone schema."""
    
    def test_default_professional(self):
        """Verify default tone is professional."""
        tone = ResponseTone()
        
        assert tone.default == "professional"
        assert tone.overrides == {}
    
    def test_valid_tones(self):
        """Verify all valid tones are accepted."""
        for tone_value in ["professional", "friendly", "urgent"]:
            tone = ResponseTone(default=tone_value)
            assert tone.default == tone_value
    
    def test_invalid_tone(self):
        """Verify invalid tone is rejected."""
        with pytest.raises(ValidationError):
            ResponseTone(default="casual")
    
    def test_overrides(self):
        """Verify sender-specific overrides work."""
        tone = ResponseTone(
            default="professional",
            overrides={"friend@test.com": "friendly"}
        )
        
        assert tone.overrides["friend@test.com"] == "friendly"


class TestSchedulingPreferences:
    """Tests for SchedulingPreferences schema."""
    
    def test_default_values(self):
        """Verify default scheduling values."""
        prefs = SchedulingPreferences()
        
        assert prefs.default_duration_minutes == 30
        assert prefs.preferred_times == ["14:00-17:00"]
        assert prefs.buffer_minutes == 15
    
    def test_duration_bounds(self):
        """Verify duration must be within bounds."""
        # Valid minimum
        prefs = SchedulingPreferences(default_duration_minutes=15)
        assert prefs.default_duration_minutes == 15
        
        # Valid maximum
        prefs = SchedulingPreferences(default_duration_minutes=480)
        assert prefs.default_duration_minutes == 480
        
        # Invalid - too short
        with pytest.raises(ValidationError):
            SchedulingPreferences(default_duration_minutes=10)
        
        # Invalid - too long
        with pytest.raises(ValidationError):
            SchedulingPreferences(default_duration_minutes=500)
    
    def test_buffer_bounds(self):
        """Verify buffer must be within bounds."""
        # Valid
        prefs = SchedulingPreferences(buffer_minutes=0)
        assert prefs.buffer_minutes == 0
        
        prefs = SchedulingPreferences(buffer_minutes=60)
        assert prefs.buffer_minutes == 60
        
        # Invalid
        with pytest.raises(ValidationError):
            SchedulingPreferences(buffer_minutes=-5)
        
        with pytest.raises(ValidationError):
            SchedulingPreferences(buffer_minutes=90)


class TestUserPreferences:
    """Tests for UserPreferences schema."""
    
    def test_default_preferences(self):
        """Verify default preferences are created correctly."""
        prefs = UserPreferences()
        
        assert isinstance(prefs.triage_rules, TriageRules)
        assert isinstance(prefs.response_tone, ResponseTone)
        assert isinstance(prefs.scheduling, SchedulingPreferences)
        assert prefs.last_updated is None
    
    def test_to_dict(self):
        """Verify conversion to dictionary."""
        prefs = UserPreferences(
            triage_rules=TriageRules(ignore_senders=["spam@test.com"]),
            response_tone=ResponseTone(default="friendly"),
        )
        
        data = prefs.to_dict()
        
        assert isinstance(data, dict)
        assert data["triage_rules"]["ignore_senders"] == ["spam@test.com"]
        assert data["response_tone"]["default"] == "friendly"
    
    def test_from_dict(self):
        """Verify creation from dictionary."""
        data = {
            "triage_rules": {"ignore_senders": ["spam@test.com"]},
            "response_tone": {"default": "friendly", "overrides": {}},
            "scheduling": {"default_duration_minutes": 60},
        }
        
        prefs = UserPreferences.from_dict(data)
        
        assert prefs.triage_rules.ignore_senders == ["spam@test.com"]
        assert prefs.response_tone.default == "friendly"
        assert prefs.scheduling.default_duration_minutes == 60
    
    def test_roundtrip(self):
        """Verify to_dict and from_dict are inverse operations."""
        original = UserPreferences(
            triage_rules=TriageRules(
                ignore_senders=["a@test.com"],
                urgent_keywords=["P0"]
            ),
            response_tone=ResponseTone(
                default="urgent",
                overrides={"vip@test.com": "friendly"}
            ),
            scheduling=SchedulingPreferences(
                default_duration_minutes=45,
                preferred_times=["09:00-12:00", "14:00-17:00"]
            ),
            last_updated=datetime(2026, 1, 10, 12, 0, 0)
        )
        
        data = original.to_dict()
        restored = UserPreferences.from_dict(data)
        
        assert restored.triage_rules.ignore_senders == original.triage_rules.ignore_senders
        assert restored.response_tone.default == original.response_tone.default
        assert restored.scheduling.default_duration_minutes == original.scheduling.default_duration_minutes
