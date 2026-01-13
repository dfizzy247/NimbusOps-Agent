"""End-to-end tests for triage routing logic."""

import pytest
from unittest.mock import patch, MagicMock

from src.graph import route_after_triage, route_after_feedback
from src.state import AgentState


class TestTriageRouting:
    """Tests for triage decision routing."""
    
    def test_route_ignore_to_done(self):
        """Verify ignore decision routes to done node."""
        state: AgentState = {
            "messages": [],
            "triage_decision": "ignore",
            "clarification_question": None,
            "pending_tool_call": None,
            "human_feedback": None,
            "memory_namespace": "user:test",
            "user_preferences": None,
            "should_update_memory": False,
            "final_action": None,
        }
        
        result = route_after_triage(state)
        assert result == "done"
    
    def test_route_notify_to_interrupt(self):
        """Verify notify decision routes to notify_interrupt node."""
        state: AgentState = {
            "messages": [],
            "triage_decision": "notify",
            "clarification_question": None,
            "pending_tool_call": None,
            "human_feedback": None,
            "memory_namespace": "user:test",
            "user_preferences": None,
            "should_update_memory": False,
            "final_action": None,
        }
        
        result = route_after_triage(state)
        assert result == "notify_interrupt"
    
    def test_route_respond_to_draft(self):
        """Verify respond decision routes to draft_response node."""
        state: AgentState = {
            "messages": [],
            "triage_decision": "respond",
            "clarification_question": None,
            "pending_tool_call": None,
            "human_feedback": None,
            "memory_namespace": "user:test",
            "user_preferences": None,
            "should_update_memory": False,
            "final_action": None,
        }
        
        result = route_after_triage(state)
        assert result == "draft_response"
    
    def test_route_schedule_to_interrupt(self):
        """Verify schedule_meeting decision routes to schedule_interrupt node."""
        state: AgentState = {
            "messages": [],
            "triage_decision": "schedule_meeting",
            "clarification_question": None,
            "pending_tool_call": None,
            "human_feedback": None,
            "memory_namespace": "user:test",
            "user_preferences": None,
            "should_update_memory": False,
            "final_action": None,
        }
        
        result = route_after_triage(state)
        assert result == "schedule_interrupt"
    
    def test_route_clarify_to_interrupt(self):
        """Verify clarify decision routes to clarify_interrupt node."""
        state: AgentState = {
            "messages": [],
            "triage_decision": "clarify",
            "clarification_question": "What do you mean?",
            "pending_tool_call": None,
            "human_feedback": None,
            "memory_namespace": "user:test",
            "user_preferences": None,
            "should_update_memory": False,
            "final_action": None,
        }
        
        result = route_after_triage(state)
        assert result == "clarify_interrupt"
    
    def test_route_none_decision_to_done(self):
        """Verify None decision defaults to done node."""
        state: AgentState = {
            "messages": [],
            "triage_decision": None,
            "clarification_question": None,
            "pending_tool_call": None,
            "human_feedback": None,
            "memory_namespace": "user:test",
            "user_preferences": None,
            "should_update_memory": False,
            "final_action": None,
        }
        
        result = route_after_triage(state)
        assert result == "done"


class TestFeedbackRouting:
    """Tests for post-feedback routing."""
    
    def test_route_to_memory_update_when_flagged(self):
        """Verify routing to update_memory when should_update_memory is True."""
        state: AgentState = {
            "messages": [],
            "triage_decision": "respond",
            "clarification_question": None,
            "pending_tool_call": None,
            "human_feedback": {"action": "feedback", "content": "Use friendly tone"},
            "memory_namespace": "user:test",
            "user_preferences": None,
            "should_update_memory": True,
            "final_action": "feedback_received",
        }
        
        result = route_after_feedback(state)
        assert result == "update_memory"
    
    def test_route_to_done_when_not_flagged(self):
        """Verify routing to done when should_update_memory is False."""
        state: AgentState = {
            "messages": [],
            "triage_decision": "respond",
            "clarification_question": None,
            "pending_tool_call": None,
            "human_feedback": {"action": "accept"},
            "memory_namespace": "user:test",
            "user_preferences": None,
            "should_update_memory": False,
            "final_action": "executed_write_email",
        }
        
        result = route_after_feedback(state)
        assert result == "done"


class TestTriageNodeUnit:
    """Unit tests for triage node helper functions."""
    
    def test_triage_empty_messages_returns_ignore(self):
        """Verify triage handles empty messages gracefully without calling LLM."""
        from src.nodes.triage import triage_message
        
        state: AgentState = {
            "messages": [],
            "triage_decision": None,
            "clarification_question": None,
            "pending_tool_call": None,
            "human_feedback": None,
            "memory_namespace": "user:test",
            "user_preferences": None,
            "should_update_memory": False,
            "final_action": None,
        }
        
        # Empty messages should return ignore without calling LLM
        result = triage_message(state)
        
        assert result["triage_decision"] == "ignore"
        assert result["clarification_question"] is None
    
    def test_format_preferences_empty(self):
        """Verify empty preferences are formatted correctly."""
        from src.nodes.triage import _format_preferences
        
        result = _format_preferences({})
        assert result == "No preferences set yet."
    
    def test_format_preferences_with_ignore_senders(self):
        """Verify ignore senders are formatted correctly."""
        from src.nodes.triage import _format_preferences
        
        preferences = {
            "triage_rules": {"ignore_senders": ["spam@test.com", "newsletter@test.com"]}
        }
        result = _format_preferences(preferences)
        
        assert "spam@test.com" in result
        assert "newsletter@test.com" in result
    
    def test_format_preferences_with_urgent_keywords(self):
        """Verify urgent keywords are formatted correctly."""
        from src.nodes.triage import _format_preferences
        
        preferences = {
            "triage_rules": {"urgent_keywords": ["P0", "outage"]}
        }
        result = _format_preferences(preferences)
        
        assert "P0" in result
        assert "outage" in result
    
    def test_format_preferences_with_tone(self):
        """Verify response tone is formatted correctly."""
        from src.nodes.triage import _format_preferences
        
        preferences = {
            "response_tone": {"default": "friendly"}
        }
        result = _format_preferences(preferences)
        
        assert "friendly" in result
    
    def test_format_preferences_complete(self):
        """Verify complete preferences are formatted correctly."""
        from src.nodes.triage import _format_preferences
        
        preferences = {
            "triage_rules": {
                "ignore_senders": ["spam@test.com"],
                "urgent_keywords": ["P0"]
            },
            "response_tone": {
                "default": "professional",
                "overrides": {"vip@client.com": "friendly"}
            },
            "scheduling": {
                "default_duration_minutes": 60,
                "preferred_times": ["09:00-12:00"]
            }
        }
        result = _format_preferences(preferences)
        
        assert "spam@test.com" in result
        assert "P0" in result
        assert "professional" in result
        assert "friendly" in result
        assert "60 minutes" in result
        assert "09:00-12:00" in result
