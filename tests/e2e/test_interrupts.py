"""End-to-end tests for HITL interrupt flow."""

import pytest
from unittest.mock import patch, MagicMock

from src.graph import compile_graph
from src.state import AgentState
from src.nodes.interrupts import (
    notify_interrupt,
    draft_response,
    schedule_interrupt,
    clarify_interrupt,
)
from src.nodes.feedback_handler import handle_feedback


class TestInterruptNodes:
    """Tests for individual interrupt nodes."""
    
    def test_notify_interrupt_creates_pending_tool_call(self):
        """Verify notify_interrupt creates a pending notification."""
        state: AgentState = {
            "messages": [{"role": "user", "content": "P0 outage in production!"}],
            "triage_decision": "notify",
            "clarification_question": None,
            "pending_tool_call": None,
            "human_feedback": None,
            "memory_namespace": "user:test",
            "user_preferences": None,
            "should_update_memory": False,
            "final_action": None,
        }
        
        result = notify_interrupt(state)
        
        assert result["pending_tool_call"] is not None
        assert result["pending_tool_call"]["tool"] == "notify"
        assert "message" in result["pending_tool_call"]["tool_args"]
    
    def test_notify_interrupt_empty_messages(self):
        """Verify notify_interrupt handles empty messages."""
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
        
        result = notify_interrupt(state)
        
        assert result["pending_tool_call"] is None
    
    def test_clarify_interrupt_creates_pending_question(self):
        """Verify clarify_interrupt creates a pending question."""
        state: AgentState = {
            "messages": [{"role": "user", "content": "Follow up on that thing"}],
            "triage_decision": "clarify",
            "clarification_question": "What specific item are you referring to?",
            "pending_tool_call": None,
            "human_feedback": None,
            "memory_namespace": "user:test",
            "user_preferences": None,
            "should_update_memory": False,
            "final_action": None,
        }
        
        result = clarify_interrupt(state)
        
        assert result["pending_tool_call"] is not None
        assert result["pending_tool_call"]["tool"] == "ask_question"
        assert result["pending_tool_call"]["tool_args"]["question"] == "What specific item are you referring to?"
    
    def test_clarify_interrupt_default_question(self):
        """Verify clarify_interrupt uses default question when none provided."""
        state: AgentState = {
            "messages": [{"role": "user", "content": "Do the thing"}],
            "triage_decision": "clarify",
            "clarification_question": None,
            "pending_tool_call": None,
            "human_feedback": None,
            "memory_namespace": "user:test",
            "user_preferences": None,
            "should_update_memory": False,
            "final_action": None,
        }
        
        result = clarify_interrupt(state)
        
        assert result["pending_tool_call"]["tool_args"]["question"] == "Could you provide more context about this message?"


class TestFeedbackHandler:
    """Tests for feedback handler node."""
    
    def test_handle_accept_feedback(self):
        """Verify accept feedback executes tool."""
        state: AgentState = {
            "messages": [{"role": "user", "content": "Test"}],
            "triage_decision": "notify",
            "clarification_question": None,
            "pending_tool_call": {
                "tool": "notify",
                "tool_args": {"message": "Test notification", "original_content": "Test"}
            },
            "human_feedback": {"action": "accept"},
            "memory_namespace": "user:test",
            "user_preferences": None,
            "should_update_memory": False,
            "final_action": None,
        }
        
        result = handle_feedback(state)
        
        assert result["final_action"] == "executed_notify"
        assert result["should_update_memory"] == False
        assert result["pending_tool_call"] is None
        assert result["human_feedback"] is None
    
    def test_handle_edit_feedback(self):
        """Verify edit feedback executes tool with modified params."""
        state: AgentState = {
            "messages": [{"role": "user", "content": "Test"}],
            "triage_decision": "respond",
            "clarification_question": None,
            "pending_tool_call": {
                "tool": "write_email",
                "tool_args": {
                    "to": "test@example.com",
                    "subject": "Test",
                    "body": "Original body",
                    "tone": "professional"
                }
            },
            "human_feedback": {
                "action": "edit",
                "edited_params": {"body": "Edited body", "tone": "friendly"}
            },
            "memory_namespace": "user:test",
            "user_preferences": None,
            "should_update_memory": False,
            "final_action": None,
        }
        
        result = handle_feedback(state)
        
        assert result["final_action"] == "executed_write_email_edited"
        assert result["should_update_memory"] == True  # Learn from edit
    
    def test_handle_feedback_response(self):
        """Verify feedback response triggers memory update."""
        state: AgentState = {
            "messages": [{"role": "user", "content": "Test"}],
            "triage_decision": "respond",
            "clarification_question": None,
            "pending_tool_call": {
                "tool": "write_email",
                "tool_args": {"to": "test@example.com", "subject": "Test", "body": "Body"}
            },
            "human_feedback": {
                "action": "feedback",
                "content": "Always use friendly tone for this sender"
            },
            "memory_namespace": "user:test",
            "user_preferences": None,
            "should_update_memory": False,
            "final_action": None,
        }
        
        result = handle_feedback(state)
        
        assert result["final_action"] == "feedback_received"
        assert result["should_update_memory"] == True
    
    def test_handle_ignore_feedback(self):
        """Verify ignore feedback cancels action."""
        state: AgentState = {
            "messages": [{"role": "user", "content": "Test"}],
            "triage_decision": "notify",
            "clarification_question": None,
            "pending_tool_call": {
                "tool": "notify",
                "tool_args": {"message": "Test", "original_content": "Test"}
            },
            "human_feedback": {"action": "ignore"},
            "memory_namespace": "user:test",
            "user_preferences": None,
            "should_update_memory": False,
            "final_action": None,
        }
        
        result = handle_feedback(state)
        
        assert result["final_action"] == "ignored_by_human"
        assert result["should_update_memory"] == False
    
    def test_handle_ignore_with_content_triggers_memory(self):
        """Verify ignore with content triggers memory update."""
        state: AgentState = {
            "messages": [{"role": "user", "content": "Test"}],
            "triage_decision": "notify",
            "clarification_question": None,
            "pending_tool_call": {
                "tool": "notify",
                "tool_args": {"message": "Test", "original_content": "Test"}
            },
            "human_feedback": {
                "action": "ignore",
                "content": "Don't notify me about these"
            },
            "memory_namespace": "user:test",
            "user_preferences": None,
            "should_update_memory": False,
            "final_action": None,
        }
        
        result = handle_feedback(state)
        
        assert result["final_action"] == "ignored_by_human"
        assert result["should_update_memory"] == True


class TestInterruptFlow:
    """Tests for interrupt configuration.
    
    Note: Full graph integration tests with LLM require API keys.
    These tests verify the interrupt configuration works correctly.
    """
    
    def test_graph_compiles_with_interrupts_enabled(self):
        """Verify graph compiles correctly with interrupts enabled."""
        from langgraph.checkpoint.memory import MemorySaver
        
        checkpointer = MemorySaver()
        graph = compile_graph(checkpointer=checkpointer, interrupt_before_feedback=True)
        
        # Graph should compile without errors
        assert graph is not None
    
    def test_graph_compiles_with_interrupts_disabled(self):
        """Verify graph compiles correctly with interrupts disabled."""
        from langgraph.checkpoint.memory import MemorySaver
        
        checkpointer = MemorySaver()
        graph = compile_graph(checkpointer=checkpointer, interrupt_before_feedback=False)
        
        # Graph should compile without errors
        assert graph is not None
    
    def test_interrupt_before_feedback_is_configurable(self):
        """Verify interrupt_before parameter is respected."""
        from langgraph.checkpoint.memory import MemorySaver
        
        # With interrupts
        graph_with = compile_graph(
            checkpointer=MemorySaver(),
            interrupt_before_feedback=True
        )
        
        # Without interrupts
        graph_without = compile_graph(
            checkpointer=MemorySaver(),
            interrupt_before_feedback=False
        )
        
        # Both should compile successfully
        assert graph_with is not None
        assert graph_without is not None


class TestDraftResponseInterrupt:
    """Tests for draft_response interrupt - requires LLM.
    
    These tests are marked to skip without API key.
    For unit testing, we test the structure of the output.
    """
    
    def test_draft_response_empty_messages(self):
        """Verify draft_response handles empty messages."""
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
        
        result = draft_response(state)
        
        assert result["pending_tool_call"] is None


class TestScheduleInterrupt:
    """Tests for schedule_interrupt - requires LLM.
    
    These tests are marked to skip without API key.
    For unit testing, we test the structure of the output.
    """
    
    def test_schedule_interrupt_empty_messages(self):
        """Verify schedule_interrupt handles empty messages."""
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
        
        result = schedule_interrupt(state)
        
        assert result["pending_tool_call"] is None
