"""Unit tests for triage logic and schemas."""

import pytest
from pydantic import ValidationError

from src.schemas.triage import TriageDecision, TriageCategory


class TestTriageDecision:
    """Tests for TriageDecision schema."""
    
    def test_valid_decision_respond(self):
        """Verify valid respond decision is accepted."""
        decision = TriageDecision(
            decision="respond",
            reasoning="User asked a question"
        )
        
        assert decision.decision == "respond"
        assert decision.reasoning == "User asked a question"
        assert decision.clarification_question is None
        assert decision.confidence == 1.0
    
    def test_valid_decision_clarify_with_question(self):
        """Verify clarify decision with question is accepted."""
        decision = TriageDecision(
            decision="clarify",
            reasoning="Message is ambiguous",
            clarification_question="What do you mean by 'that'?"
        )
        
        assert decision.decision == "clarify"
        assert decision.clarification_question == "What do you mean by 'that'?"
    
    def test_valid_decision_with_confidence(self):
        """Verify confidence score is accepted."""
        decision = TriageDecision(
            decision="notify",
            reasoning="FYI message",
            confidence=0.85
        )
        
        assert decision.confidence == 0.85
    
    def test_invalid_decision_type(self):
        """Verify invalid decision type is rejected."""
        with pytest.raises(ValidationError):
            TriageDecision(
                decision="invalid_type",
                reasoning="Test"
            )
    
    def test_confidence_bounds(self):
        """Verify confidence must be between 0 and 1."""
        with pytest.raises(ValidationError):
            TriageDecision(
                decision="respond",
                reasoning="Test",
                confidence=1.5
            )
        
        with pytest.raises(ValidationError):
            TriageDecision(
                decision="respond",
                reasoning="Test",
                confidence=-0.1
            )
    
    def test_all_decision_types(self):
        """Verify all decision types are valid."""
        valid_types = ["ignore", "notify", "respond", "schedule_meeting", "clarify"]
        
        for decision_type in valid_types:
            decision = TriageDecision(
                decision=decision_type,
                reasoning=f"Test {decision_type}"
            )
            assert decision.decision == decision_type


class TestTriageCategory:
    """Tests for TriageCategory enum."""
    
    def test_enum_values(self):
        """Verify enum has all expected values."""
        assert TriageCategory.IGNORE.value == "ignore"
        assert TriageCategory.NOTIFY.value == "notify"
        assert TriageCategory.RESPOND.value == "respond"
        assert TriageCategory.SCHEDULE_MEETING.value == "schedule_meeting"
        assert TriageCategory.CLARIFY.value == "clarify"
    
    def test_enum_count(self):
        """Verify enum has exactly 5 categories."""
        assert len(TriageCategory) == 5
