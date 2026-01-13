"""Tests for graph compilation and structure."""

import pytest
from src.graph import create_graph, compile_graph, get_agent


class TestGraphCreation:
    """Tests for graph creation and compilation."""
    
    def test_create_graph_returns_builder(self):
        """Verify graph builder is created without errors."""
        builder = create_graph()
        
        assert builder is not None
    
    def test_compile_graph_succeeds(self):
        """Verify graph compiles without errors."""
        graph = compile_graph()
        
        assert graph is not None
    
    def test_get_agent_returns_compiled_graph(self):
        """Verify get_agent returns a usable graph."""
        agent = get_agent()
        
        assert agent is not None
    
    def test_graph_has_expected_nodes(self):
        """Verify graph contains all expected nodes."""
        builder = create_graph()
        
        expected_nodes = [
            "load_memory",
            "triage_message",
            "notify_interrupt",
            "draft_response",
            "schedule_interrupt",
            "clarify_interrupt",
            "handle_feedback",
            "update_memory",
            "done",
        ]
        
        for node in expected_nodes:
            assert node in builder.nodes, f"Missing node: {node}"
