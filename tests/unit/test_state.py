"""Unit tests for agent state."""

import pytest
from src.state import AgentState, create_initial_state


class TestAgentState:
    """Tests for AgentState schema."""
    
    def test_create_initial_state(self):
        """Verify initial state is created correctly."""
        state = create_initial_state(
            message="Test message",
            memory_namespace="user:test"
        )
        
        assert len(state["messages"]) == 1
        assert state["messages"][0]["content"] == "Test message"
        assert state["memory_namespace"] == "user:test"
        assert state["triage_decision"] is None
        assert state["pending_tool_call"] is None
        assert state["human_feedback"] is None
        assert state["user_preferences"] is None
        assert state["should_update_memory"] == False
        assert state["final_action"] is None
    
    def test_create_initial_state_default_namespace(self):
        """Verify default namespace is used when not specified."""
        state = create_initial_state(message="Test")
        
        assert state["memory_namespace"] == "user:default"
    
    def test_state_fields_are_optional(self):
        """Verify state can be created with minimal fields."""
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
        
        # Should not raise any errors
        assert state["messages"] == []
