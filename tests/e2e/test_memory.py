"""End-to-end tests for memory persistence and learning."""

import pytest
from unittest.mock import patch, MagicMock

from src.state import AgentState
from src.nodes.memory import (
    load_memory,
    update_memory,
    get_memory_store,
    clear_memory_store,
    set_preferences,
    _merge_preferences,
    PreferenceUpdate,
)


class TestMemoryPersistence:
    """Tests for memory persistence across invocations."""
    
    def setup_method(self):
        """Clear memory store before each test."""
        clear_memory_store()
    
    def test_preferences_persist_across_loads(self):
        """Verify preferences persist across separate load calls."""
        # Set initial preferences
        initial_prefs = {
            "triage_rules": {"ignore_senders": ["spam@test.com"]},
            "response_tone": {"default": "friendly"},
        }
        set_preferences("user:alice", initial_prefs)
        
        # First load
        state1: AgentState = {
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
        result1 = load_memory(state1)
        
        # Second load (simulating new invocation)
        state2: AgentState = {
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
        result2 = load_memory(state2)
        
        # Both should return same preferences
        assert result1["user_preferences"] == initial_prefs
        assert result2["user_preferences"] == initial_prefs
    
    def test_different_users_have_separate_preferences(self):
        """Verify different namespaces maintain separate preferences."""
        set_preferences("user:alice", {"response_tone": {"default": "friendly"}})
        set_preferences("user:bob", {"response_tone": {"default": "professional"}})
        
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
        
        assert result_alice["user_preferences"]["response_tone"]["default"] == "friendly"
        assert result_bob["user_preferences"]["response_tone"]["default"] == "professional"


class TestPreferenceMerging:
    """Tests for preference merging logic."""
    
    def test_merge_adds_new_ignore_senders(self):
        """Verify new ignore senders are added to existing list."""
        current = {
            "triage_rules": {"ignore_senders": ["spam@test.com"]}
        }
        
        updates = PreferenceUpdate(
            triage_rules={"ignore_senders": ["newsletter@test.com"]},
            reasoning="User rejected notification from newsletter"
        )
        
        result = _merge_preferences(current, updates)
        
        assert "spam@test.com" in result["triage_rules"]["ignore_senders"]
        assert "newsletter@test.com" in result["triage_rules"]["ignore_senders"]
    
    def test_merge_deduplicates_lists(self):
        """Verify duplicate entries are removed during merge."""
        current = {
            "triage_rules": {"ignore_senders": ["spam@test.com"]}
        }
        
        updates = PreferenceUpdate(
            triage_rules={"ignore_senders": ["spam@test.com", "new@test.com"]},
            reasoning="Test"
        )
        
        result = _merge_preferences(current, updates)
        
        # Should have exactly 2 unique entries
        assert len(result["triage_rules"]["ignore_senders"]) == 2
    
    def test_merge_updates_response_tone_default(self):
        """Verify response tone default is updated."""
        current = {
            "response_tone": {"default": "professional"}
        }
        
        updates = PreferenceUpdate(
            response_tone={"default": "friendly"},
            reasoning="User prefers friendly tone"
        )
        
        result = _merge_preferences(current, updates)
        
        assert result["response_tone"]["default"] == "friendly"
    
    def test_merge_adds_tone_overrides(self):
        """Verify sender-specific tone overrides are added."""
        current = {
            "response_tone": {
                "default": "professional",
                "overrides": {"vip@client.com": "friendly"}
            }
        }
        
        updates = PreferenceUpdate(
            response_tone={"overrides": {"support@client.com": "urgent"}},
            reasoning="User wants urgent tone for support"
        )
        
        result = _merge_preferences(current, updates)
        
        assert result["response_tone"]["overrides"]["vip@client.com"] == "friendly"
        assert result["response_tone"]["overrides"]["support@client.com"] == "urgent"
    
    def test_merge_updates_scheduling(self):
        """Verify scheduling preferences are updated."""
        current = {
            "scheduling": {"default_duration_minutes": 30}
        }
        
        updates = PreferenceUpdate(
            scheduling={"default_duration_minutes": 60},
            reasoning="User prefers longer meetings"
        )
        
        result = _merge_preferences(current, updates)
        
        assert result["scheduling"]["default_duration_minutes"] == 60
    
    def test_merge_preserves_unrelated_fields(self):
        """Verify fields not in update are preserved."""
        current = {
            "triage_rules": {"ignore_senders": ["spam@test.com"]},
            "response_tone": {"default": "professional"},
            "scheduling": {"default_duration_minutes": 30},
        }
        
        updates = PreferenceUpdate(
            response_tone={"default": "friendly"},
            reasoning="Only updating tone"
        )
        
        result = _merge_preferences(current, updates)
        
        # Triage rules and scheduling should be preserved
        assert result["triage_rules"]["ignore_senders"] == ["spam@test.com"]
        assert result["scheduling"]["default_duration_minutes"] == 30
        # Tone should be updated
        assert result["response_tone"]["default"] == "friendly"


class TestMemoryUpdate:
    """Tests for memory update with feedback."""
    
    def setup_method(self):
        """Clear memory store before each test."""
        clear_memory_store()
    
    def test_update_skipped_for_accept_action(self):
        """Verify memory update is skipped for accept feedback."""
        state: AgentState = {
            "messages": [{"role": "user", "content": "Test"}],
            "triage_decision": "respond",
            "clarification_question": None,
            "pending_tool_call": None,
            "human_feedback": {"action": "accept"},
            "memory_namespace": "user:test",
            "user_preferences": {},
            "should_update_memory": False,
            "final_action": None,
        }
        
        result = update_memory(state)
        
        # Should return empty dict (no updates)
        assert result == {}
    
    def test_update_skipped_for_ignore_action(self):
        """Verify memory update is skipped for ignore feedback without content."""
        state: AgentState = {
            "messages": [{"role": "user", "content": "Test"}],
            "triage_decision": "notify",
            "clarification_question": None,
            "pending_tool_call": None,
            "human_feedback": {"action": "ignore"},
            "memory_namespace": "user:test",
            "user_preferences": {},
            "should_update_memory": False,
            "final_action": None,
        }
        
        result = update_memory(state)
        
        # Should return empty dict (no updates)
        assert result == {}


class TestMemoryInfluence:
    """Tests for memory influencing agent decisions."""
    
    def setup_method(self):
        """Clear memory store before each test."""
        clear_memory_store()
    
    def test_loaded_preferences_available_in_state(self):
        """Verify loaded preferences are available for downstream nodes."""
        preferences = {
            "triage_rules": {
                "ignore_senders": ["spam@test.com"],
                "urgent_keywords": ["P0", "outage"]
            },
            "response_tone": {"default": "professional"},
            "scheduling": {"default_duration_minutes": 45}
        }
        set_preferences("user:daniel", preferences)
        
        state: AgentState = {
            "messages": [{"role": "user", "content": "P0 outage in production!"}],
            "triage_decision": None,
            "clarification_question": None,
            "pending_tool_call": None,
            "human_feedback": None,
            "memory_namespace": "user:daniel",
            "user_preferences": None,
            "should_update_memory": False,
            "final_action": None,
        }
        
        result = load_memory(state)
        
        # Preferences should be loaded and available
        assert result["user_preferences"]["triage_rules"]["urgent_keywords"] == ["P0", "outage"]
        assert result["user_preferences"]["response_tone"]["default"] == "professional"
        assert result["user_preferences"]["scheduling"]["default_duration_minutes"] == 45
    
    def test_preferences_format_for_triage(self):
        """Verify preferences are formatted correctly for triage prompt."""
        from src.nodes.triage import _format_preferences
        
        preferences = {
            "triage_rules": {
                "ignore_senders": ["spam@test.com"],
                "urgent_keywords": ["P0"]
            },
            "response_tone": {"default": "friendly"},
            "scheduling": {"default_duration_minutes": 60}
        }
        
        formatted = _format_preferences(preferences)
        
        assert "spam@test.com" in formatted
        assert "P0" in formatted
        assert "friendly" in formatted
        assert "60 minutes" in formatted
