"""Unit tests for memory operations."""

import pytest
from src.nodes.memory import (
    load_memory,
    get_memory_store,
    clear_memory_store,
    set_preferences,
)
from src.state import AgentState


class TestMemoryLoad:
    """Tests for memory load operations."""
    
    def setup_method(self):
        """Clear memory store before each test."""
        clear_memory_store()
    
    def test_load_memory_empty_store(self):
        """Verify empty preferences returned when store is empty."""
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
        
        result = load_memory(state)
        
        assert result["user_preferences"] == {}
    
    def test_load_memory_with_existing_preferences(self):
        """Verify preferences are loaded from store."""
        preferences = {
            "triage_rules": {"ignore_senders": ["spam@test.com"]},
            "response_tone": {"default": "friendly"},
        }
        set_preferences("user:test", preferences)
        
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
        
        result = load_memory(state)
        
        assert result["user_preferences"] == preferences
    
    def test_load_memory_different_namespaces(self):
        """Verify different namespaces have separate preferences."""
        set_preferences("user:alice", {"response_tone": {"default": "professional"}})
        set_preferences("user:bob", {"response_tone": {"default": "friendly"}})
        
        state_alice: AgentState = {
            "messages": [],
            "triage_decision": None,
            "clarification_question": None,
            "pending_tool_call": None,
            "human_feedback": None,
            "memory_namespace": "user:alice",
            "user_preferences": None,
            "should_update_memory": False,
            "final_action": None,
        }
        
        state_bob: AgentState = {
            "messages": [],
            "triage_decision": None,
            "clarification_question": None,
            "pending_tool_call": None,
            "human_feedback": None,
            "memory_namespace": "user:bob",
            "user_preferences": None,
            "should_update_memory": False,
            "final_action": None,
        }
        
        result_alice = load_memory(state_alice)
        result_bob = load_memory(state_bob)
        
        assert result_alice["user_preferences"]["response_tone"]["default"] == "professional"
        assert result_bob["user_preferences"]["response_tone"]["default"] == "friendly"


class TestMemoryStore:
    """Tests for memory store utility functions."""
    
    def setup_method(self):
        """Clear memory store before each test."""
        clear_memory_store()
    
    def test_clear_memory_store(self):
        """Verify memory store is cleared."""
        set_preferences("user:test", {"key": "value"})
        clear_memory_store()
        
        assert get_memory_store() == {}
    
    def test_set_preferences(self):
        """Verify preferences can be set directly."""
        preferences = {"test": "data"}
        set_preferences("user:test", preferences)
        
        store = get_memory_store()
        assert store["user:test"] == preferences
